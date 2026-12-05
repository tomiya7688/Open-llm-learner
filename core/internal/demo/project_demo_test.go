package demo

import (
	"context"
	"errors"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestProjectRunsFlowFromPackages":"Projectフォルダの中のMODと入口のFlowだけで、多段のFlowが動くことを確かめる"},
//
//	"処理":["Projectを作り、MODをpackages/modsへ入れる","入口のFlowを書いて保存し、開き直す","MODを探して登録し、能力を束縛する","権限を付与して実行し、結果を見る"]}
func TestProjectRunsFlowFromPackages(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "試験")
	if err != nil {
		t.Fatal(err)
	}
	modsDir := filepath.Join(p.Dir, "packages", "mods")
	if err := os.MkdirAll(modsDir, 0o755); err != nil {
		t.Fatal(err)
	}
	for _, m := range []struct{ id, pkg, bin string }{
		{"official.file", "file", "file-mod"},
		{"official.text", "text", "text-mod"},
	} {
		built := buildPackage(t, m.id, m.pkg, m.bin)
		if err := os.Rename(built, filepath.Join(modsDir, m.id)); err != nil {
			t.Fatal(err)
		}
	}

	flowRel := filepath.Join("flows", "read-upper.flow.json")
	if err := os.MkdirAll(filepath.Join(p.Dir, "flows"), 0o755); err != nil {
		t.Fatal(err)
	}
	flowBody := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"read","type":"mod","mod":"official.file","action":"read_text"},
		         {"id":"up","type":"mod","mod":"official.text","action":"upper"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.path","to":"read.path"},{"from":"read.text","to":"up.text"},
		         {"from":"up.text","to":"end.text"}]}`
	if err := os.WriteFile(filepath.Join(p.Dir, flowRel), []byte(flowBody), 0o644); err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"default": flowRel}
	p.Capabilities = map[string]project.Binding{
		"filesystem.read_text": {Mod: "official.file", Action: "read_text"},
		"text.upper":           {Mod: "official.text", Action: "upper"},
	}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}

	opened, err := project.Open(p.Dir)
	if err != nil {
		t.Fatal(err)
	}
	found, err := project.Discover(opened.ModRoots("", "")...)
	if err != nil {
		t.Fatal(err)
	}
	policy := permission.NewPolicy()
	h := host.New(policy)
	defer h.Shutdown()
	if err := project.RegisterAll(h, found); err != nil {
		t.Fatal(err)
	}
	if err := opened.Bind(h); err != nil {
		t.Fatal(err)
	}
	f, err := opened.LoadFlow("default")
	if err != nil {
		t.Fatal(err)
	}

	src := filepath.Join(t.TempDir(), "note.txt")
	if err := os.WriteFile(src, []byte("abc"), 0o644); err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	input := map[string]any{"path": src}

	_, err = f.Run(ctx, hostInvoker{h}, input)
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != permission.CodeDenied {
		t.Fatalf("権限が無いのに通りました: %v", err)
	}

	policy.Grant("official.file", "host.filesystem.read")
	res, err := f.Run(ctx, hostInvoker{h}, input)
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["text"] != "ABC" {
		t.Fatalf("結果が違います: %v", res.Output)
	}
}
