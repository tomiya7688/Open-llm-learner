package project

import (
	"errors"
	"path/filepath"
	"testing"
)

// {"責務":{"TestDeleteSaveReportsExistence":"保存を消すと existed が true になり、2回目と無い保存は false で、危険な識別子は拒否されることを確かめる"},
//
//	"処理":["保存を書いて消す（existed=true）","もう一度消す（existed=false）","危険な識別子を拒否する"]}
func TestDeleteSaveReportsExistence(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := p.WriteSave(NewSave(Task{ID: "t1", Stages: []Stage{{ID: "one", Entry: "a"}}}, map[string]any{})); err != nil {
		t.Fatal(err)
	}
	if ok, err := p.DeleteSave("t1"); err != nil || !ok {
		t.Fatalf("保存を消せません: ok=%v err=%v", ok, err)
	}
	if ok, err := p.DeleteSave("t1"); err != nil || ok {
		t.Fatalf("無い保存で existed=true になりました: ok=%v err=%v", ok, err)
	}
	if _, err := p.DeleteSave("../x"); !errors.Is(err, ErrInvalid) {
		t.Fatalf("危険な識別子が拒否されません: %v", err)
	}
}
