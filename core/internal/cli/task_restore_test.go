package cli

import (
	"bytes"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestTaskRestoreBringsBackAndReportsArchive":"oll task restore が履歴の保存を戻し、戻す前の保存の行き先を表示することを確かめる"},
//
//	"処理":["保存を作って履歴へ移し、新しい保存を作る","履歴の名前で restore すると成功の表示が出て、保存が戻る","戻す前の保存が履歴に残る"]}
func TestTaskRestoreBringsBackAndReportsArchive(t *testing.T) {
	dir := filepath.Join(t.TempDir(), "proj")
	p, err := project.Create(dir, "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := p.WriteSave(project.Save{Task: "two"}); err != nil {
		t.Fatal(err)
	}
	if _, _, err := p.ArchiveSave("two"); err != nil {
		t.Fatal(err)
	}
	if err := p.WriteSave(project.Save{Task: "two"}); err != nil {
		t.Fatal(err)
	}
	hist, err := p.ListSaveHistory("two")
	if err != nil || len(hist) != 1 {
		t.Fatalf("履歴の準備に失敗: %v %v", hist, err)
	}
	var out bytes.Buffer
	if err := TaskRestore(dir, "two", hist[0], &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), "戻しました") || !strings.Contains(out.String(), "移しました") {
		t.Fatalf("表示が違います: %s", out.String())
	}
	after, err := p.ListSaveHistory("two")
	if err != nil || len(after) != 2 {
		t.Fatalf("戻す前の保存も履歴に残るはずです（2件）: %v %v", after, err)
	}
}

// {"責務":{"TestTaskRestoreRejectsUnknownName":"履歴に無い名前は、誤りとして返すことを確かめる"},
//
//	"処理":["存在しない名前で restore すると誤りになる"]}
func TestTaskRestoreRejectsUnknownName(t *testing.T) {
	dir := filepath.Join(t.TempDir(), "proj")
	if _, err := project.Create(dir, "demo", ""); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	if err := TaskRestore(dir, "two", "two-none.json", &out); err == nil {
		t.Fatal("履歴に無い名前が戻りました")
	}
}
