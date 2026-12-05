package project

import (
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/manifest"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
)

// {"責務":{"testFound":"試験用の見つかったMOD（宣言した権限つき）を作る"},
//
//	"引数":{"id":"MODのid","perms":"宣言した権限"},"戻り値":{"f":"見つかったMOD"}}
func testFound(id string, perms ...string) Found {
	return Found{Manifest: manifest.Manifest{ID: id, Version: "0.1.0", Permissions: perms}}
}

// {"責務":{"TestApplyGrantsGrantsDeclaredOnly":"宣言された権限だけが付与され、無いものは拒否されることを確かめる"},
//
//	"処理":["宣言した権限を付与する","Requireが通ることを見る","宣言していない権限の付与は失敗し、何も付与されないことを見る"]}
func TestApplyGrantsGrantsDeclaredOnly(t *testing.T) {
	found := []Found{testFound("m.one", "host.filesystem.read")}
	p := &Project{Mods: []ModRef{{ID: "m.one", Permissions: []string{"host.filesystem.read"}}}}
	policy := permission.NewPolicy()
	if err := p.ApplyGrants(policy, found); err != nil {
		t.Fatal(err)
	}
	if err := policy.Require(found[0].Manifest); err != nil {
		t.Fatalf("付与した権限は通るべきです: %v", err)
	}

	bad := &Project{Mods: []ModRef{{ID: "m.one", Permissions: []string{"host.network"}}}}
	policy2 := permission.NewPolicy()
	if err := bad.ApplyGrants(policy2, found); err == nil {
		t.Fatal("宣言していない権限の付与は拒否すべきです")
	}
	if err := policy2.Require(found[0].Manifest); err == nil {
		t.Fatal("拒否した場合は何も付与されないはずです")
	}
}

// {"責務":{"TestApplyGrantsRejectsUnknownMod":"見つからないMODへの付与を拒否することを確かめる"},
//
//	"処理":["見つからないidの権限を付与しようとする","誤りになることを見る"]}
func TestApplyGrantsRejectsUnknownMod(t *testing.T) {
	p := &Project{Mods: []ModRef{{ID: "missing", Permissions: []string{"host.filesystem.read"}}}}
	if err := p.ApplyGrants(permission.NewPolicy(), nil); err == nil {
		t.Fatal("見つからないMODへの付与は拒否すべきです")
	}
}
