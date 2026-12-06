package project

import (
	"bytes"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestRestoreSaveBringsBackHistory":"履歴の保存を戻すと、その内容が現在の保存になり、戻す前の保存も履歴に残ることを確かめる"},
//
//	"処理":["保存Aを書き、履歴へ移す（reset相当）","保存Bを書く","履歴のAを戻すと、現在の保存がAの内容になる","戻す前のBが履歴に残る"]}
func TestRestoreSaveBringsBackHistory(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := p.WriteSave(Save{Task: "two", Input: map[string]any{"v": "first"}}); err != nil {
		t.Fatal(err)
	}
	aBytes, err := os.ReadFile(p.savePath("two"))
	if err != nil {
		t.Fatal(err)
	}
	if _, _, err := p.ArchiveSave("two"); err != nil {
		t.Fatal(err)
	}
	if err := p.WriteSave(Save{Task: "two", Input: map[string]any{"v": "second"}}); err != nil {
		t.Fatal(err)
	}
	hist, err := p.ListSaveHistory("two")
	if err != nil || len(hist) != 1 {
		t.Fatalf("履歴は1件のはずです: %v %v", hist, err)
	}
	archived, err := p.RestoreSave("two", hist[0])
	if err != nil {
		t.Fatal(err)
	}
	if archived == "" {
		t.Fatal("戻す前の保存の場所が空です")
	}
	cur, err := os.ReadFile(p.savePath("two"))
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(cur, aBytes) {
		t.Fatalf("戻した保存の内容が違います:\n%s", cur)
	}
	after, err := p.ListSaveHistory("two")
	if err != nil || len(after) != 2 {
		t.Fatalf("戻す前の保存も履歴に残るはずです（2件）: %v %v", after, err)
	}
}

// {"責務":{"TestRestoreSaveRejectsOtherTaskAndMissing":"別のタスクの履歴や、無い名前は戻さず、現在の保存も変えないことを確かめる"},
//
//	"処理":["別のタスクの履歴の名前で戻すと誤りになる","存在しない名前も誤りになる","現在の保存は変わらない"]}
func TestRestoreSaveRejectsOtherTaskAndMissing(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := p.WriteSave(Save{Task: "other"}); err != nil {
		t.Fatal(err)
	}
	if _, _, err := p.ArchiveSave("other"); err != nil {
		t.Fatal(err)
	}
	otherHist, err := p.ListSaveHistory("other")
	if err != nil || len(otherHist) != 1 {
		t.Fatalf("履歴の準備に失敗: %v %v", otherHist, err)
	}
	if err := p.WriteSave(Save{Task: "two"}); err != nil {
		t.Fatal(err)
	}
	before, err := os.ReadFile(p.savePath("two"))
	if err != nil {
		t.Fatal(err)
	}
	if _, err := p.RestoreSave("two", otherHist[0]); err == nil {
		t.Fatal("別のタスクの履歴が戻りました")
	}
	if _, err := p.RestoreSave("two", "two-none.json"); err == nil {
		t.Fatal("無い名前が戻りました")
	}
	now, err := os.ReadFile(p.savePath("two"))
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(now, before) {
		t.Fatal("誤りの時に現在の保存が変わりました")
	}
}
