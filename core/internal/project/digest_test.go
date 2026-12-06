package project

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
)

// {"責務":{"writeTree":"試験用のMODパッケージのフォルダを作り、ファイルの内容を書く"},
//
//	"引数":{"t":"試験の枠","files":"相対パスと内容の組"},"戻り値":{"dir":"作ったフォルダ"}}
func writeTree(t *testing.T, files map[string]string) string {
	t.Helper()
	dir := t.TempDir()
	for rel, body := range files {
		path := filepath.Join(dir, filepath.FromSlash(rel))
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	return dir
}

// {"責務":{"TestPackageDigestIsStableAndDetectsChange":"要約が同じ内容で同じになり、内容・名前が変わると変わることを確かめる"},
//
//	"処理":["同じ内容の2つのフォルダは同じ要約になる","内容を1文字変えると違う要約になる","名前だけ変えても違う要約になる","sha256: で始まる"]}
func TestPackageDigestIsStableAndDetectsChange(t *testing.T) {
	files := map[string]string{"mod.json": "{}", "sub/a.txt": "hello"}
	d1, err := PackageDigest(writeTree(t, files))
	if err != nil {
		t.Fatal(err)
	}
	d2, err := PackageDigest(writeTree(t, files))
	if err != nil {
		t.Fatal(err)
	}
	if d1 != d2 || !strings.HasPrefix(d1, "sha256:") {
		t.Fatalf("同じ内容の要約が違います: %s と %s", d1, d2)
	}
	changed := map[string]string{"mod.json": "{}", "sub/a.txt": "hellO"}
	if d3, _ := PackageDigest(writeTree(t, changed)); d3 == d1 {
		t.Fatal("内容を変えた要約が同じでした")
	}
	renamed := map[string]string{"mod.json": "{}", "sub/b.txt": "hello"}
	if d4, _ := PackageDigest(writeTree(t, renamed)); d4 == d1 {
		t.Fatal("名前だけ変えた要約が同じでした")
	}
}

// {"責務":{"TestPackageDigestRejectsSymlink":"シンボリックリンクを含むフォルダは、要約を作らず誤りにすることを確かめる"},
//
//	"処理":["リンクを作れる環境でだけ試す","リンクを含むと誤りになる"]}
func TestPackageDigestRejectsSymlink(t *testing.T) {
	dir := writeTree(t, map[string]string{"mod.json": "{}"})
	if err := os.Symlink(filepath.Join(dir, "mod.json"), filepath.Join(dir, "link.json")); err != nil {
		t.Skip("シンボリックリンクを作れないため飛ばす:", err)
	}
	if _, err := PackageDigest(dir); err == nil {
		t.Fatal("シンボリックリンクを含むのに要約が作れました")
	}
}

// {"責務":{"TestCheckDigestRules":"照合の規則（空は素通し、対応外の算出方法は拒否、一致と不一致）を確かめる"},
//
//	"処理":["宣言が空なら何もしない","md5 などは対応していない誤りにする","実際と違えば誤り、一致すれば通す"]}
func TestCheckDigestRules(t *testing.T) {
	dir := writeTree(t, map[string]string{"mod.json": "{}"})
	if err := CheckDigest("m.one", "", dir); err != nil {
		t.Fatalf("宣言が空なら通るべきです: %v", err)
	}
	if err := CheckDigest("m.one", "md5:abc", dir); err == nil {
		t.Fatal("対応していない算出方法が通りました")
	}
	if err := CheckDigest("m.one", "sha256:0000", dir); err == nil {
		t.Fatal("違う要約が通りました")
	}
	actual, err := PackageDigest(dir)
	if err != nil {
		t.Fatal(err)
	}
	if err := CheckDigest("m.one", actual, dir); err != nil {
		t.Fatalf("一致する要約は通るべきです: %v", err)
	}
}

// {"責務":{"TestApplyGrantsRejectsChangedPackage":"宣言された要約と違うMODは、権限を付与せず拒否されることを確かめる"},
//
//	"処理":["要約を宣言したMODを、内容を変えたフォルダで付与しようとする","拒否され、権限は付与されないことを見る"]}
func TestApplyGrantsRejectsChangedPackage(t *testing.T) {
	dir := writeTree(t, map[string]string{"mod.json": "{}"})
	declared, err := PackageDigest(dir)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "mod.json"), []byte(`{"x":1}`), 0o644); err != nil {
		t.Fatal(err)
	}
	found := []Found{{Dir: dir, Manifest: testFound("m.one", "host.filesystem.read").Manifest}}
	p := &Project{Mods: []ModRef{{ID: "m.one", Digest: declared, Permissions: []string{"host.filesystem.read"}}}}
	policy := permission.NewPolicy()
	if err := p.ApplyGrants(policy, found); err == nil {
		t.Fatal("内容を変えたMODが付与されました")
	}
	if err := policy.Require(found[0].Manifest); err == nil {
		t.Fatal("拒否されたのに権限が付いています")
	}
}
