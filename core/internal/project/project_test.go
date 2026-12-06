package project

import (
	"errors"
	"os"
	"path/filepath"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
)

// {"責務":{"writeMod":"試験用のMODパッケージ（mod.jsonのみ）を作る"},
//
//	"引数":{"root":"置き場","id":"MODのid","capability":"能力名"},"戻り値":{"dir":"パッケージのフォルダ"}}
func writeMod(t *testing.T, root, id, capability string) string {
	t.Helper()
	dir := filepath.Join(root, id)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	body := `{"format":"open-llm-learner.mod","format_version":"1","id":"` + id + `","version":"0.1.0",` +
		`"protocol":"1.0","entry":{"command":"bin/` + id + `"},` +
		`"provides":{"act":{"capability":"` + capability + `"}}}`
	if err := os.WriteFile(filepath.Join(dir, "mod.json"), []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	return dir
}

// {"責務":{"TestCreateOpenRoundTrip":"作ったProjectを開き直すと、同じ内容になることを確かめる"},
//
//	"処理":["Projectを作って能力を足し、保存する","開き直して内容を見る"]}
func TestCreateOpenRoundTrip(t *testing.T) {
	dir := filepath.Join(t.TempDir(), "p1")
	p, err := Create(dir, "example", "例")
	if err != nil {
		t.Fatal(err)
	}
	p.Capabilities = map[string]Binding{"text.upper": {Mod: "official.text", Action: "upper"}}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	q, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	if q.ID != "example" || q.Capabilities["text.upper"].Action != "upper" {
		t.Fatalf("開き直しの内容が違います: %+v", q)
	}
}

// {"責務":{"TestOpenRejectsBadProject":"形式違い・参照先の欠落を拒否することを確かめる"},
//
//	"処理":["形式違いの project.json を開く","入口のファイルが無い project を開く","どちらも ErrInvalid になることを見る"]}
func TestOpenRejectsBadProject(t *testing.T) {
	bad := t.TempDir()
	if err := os.WriteFile(filepath.Join(bad, "project.json"),
		[]byte(`{"format":"other","format_version":1,"id":"x"}`), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := Open(bad); !errors.Is(err, ErrInvalid) {
		t.Fatalf("形式違いは ErrInvalid を期待しました: %v", err)
	}

	missing := t.TempDir()
	if err := os.WriteFile(filepath.Join(missing, "project.json"),
		[]byte(`{"format":"open-llm-learner.project","format_version":1,"id":"x","entrypoints":{"default":"flows/none.flow.json"}}`), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := Open(missing); !errors.Is(err, ErrInvalid) {
		t.Fatalf("参照先の欠落は ErrInvalid を期待しました: %v", err)
	}
}

// {"責務":{"TestDiscoverPrefersProjectPackages":"Project内のMODが、利用者・公式の同じidより優先されることを確かめる"},
//
//	"処理":["同じidのMODを3つの場所に置く","探すと、Project内のものが採られることを見る"]}
func TestDiscoverPrefersProjectPackages(t *testing.T) {
	root := t.TempDir()
	p, err := Create(filepath.Join(root, "proj"), "p", "")
	if err != nil {
		t.Fatal(err)
	}
	projectMod := writeMod(t, filepath.Join(p.Dir, "packages", "mods"), "shared.mod", "c.one")
	userDir := filepath.Join(root, "user")
	officialDir := filepath.Join(root, "official")
	writeMod(t, userDir, "shared.mod", "c.two")
	writeMod(t, officialDir, "shared.mod", "c.three")

	found, err := Discover(p.ModRoots(userDir, officialDir)...)
	if err != nil {
		t.Fatal(err)
	}
	if len(found) != 1 || found[0].Dir != projectMod {
		t.Fatalf("Project内のMODが選ばれるべきです: %+v", found)
	}
}

// {"責務":{"TestBindUsesRegisteredProvider":"Projectの能力の束縛が、登録済みのMODへ届くことを確かめる"},
//
//	"処理":["MODを探して登録する","能力を束縛する","提供しない能力を束縛すると失敗することを見る"]}
func TestBindUsesRegisteredProvider(t *testing.T) {
	root := t.TempDir()
	p, err := Create(filepath.Join(root, "proj"), "p", "")
	if err != nil {
		t.Fatal(err)
	}
	writeMod(t, filepath.Join(p.Dir, "packages", "mods"), "text.mod", "text.upper")
	found, err := Discover(p.ModRoots("", "")...)
	if err != nil {
		t.Fatal(err)
	}
	h := host.New(permission.NewPolicy())
	defer h.Shutdown()
	if err := RegisterAll(h, found); err != nil {
		t.Fatal(err)
	}

	p.Capabilities = map[string]Binding{"text.upper": {Mod: "text.mod", Action: "act"}}
	if err := p.Bind(h); err != nil {
		t.Fatalf("束縛できるはずです: %v", err)
	}
	p.Capabilities = map[string]Binding{"other.cap": {Mod: "text.mod", Action: "act"}}
	if err := p.Bind(h); err == nil {
		t.Fatal("提供しない能力の束縛は失敗すべきです")
	}
}
