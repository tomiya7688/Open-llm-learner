package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestTaskListShowsDefinitionsAndProgress":"oll task list が、定義の段階数と保存の進み具合を出し、壊れた定義は誤りとして出すことを確かめる"},
//
//	"処理":["定義が2つ（two は保存あり、broken は JSON が壊れている）を用意する",
//	  "一覧に two の段階数と成功の数、broken の定義の誤りが出ることを見る","タスクが無いProjectは「タスクはありません」と出すことを見る"]}
func TestTaskListShowsDefinitionsAndProgress(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	if err := os.WriteFile(filepath.Join(dir, "tasks", "broken.task.json"), []byte("{壊れている"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: map[string]any{}, Timeout: time.Minute}, &bytes.Buffer{}); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	if err := TaskList(dir, &out); err != nil {
		t.Fatal(err)
	}
	got := out.String()
	if !strings.Contains(got, "two") || !strings.Contains(got, "成功 2/2") {
		t.Fatalf("タスクの段階数と保存の進みが出ていません: %s", got)
	}
	if !strings.Contains(got, "broken") || !strings.Contains(got, "定義の誤り") {
		t.Fatalf("壊れた定義が誤りとして出ていません: %s", got)
	}

	empty := t.TempDir()
	p, err := project.Create(filepath.Join(empty, "p"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	out.Reset()
	if err := TaskList(p.Dir, &out); err != nil || !strings.Contains(out.String(), "タスクはありません") {
		t.Fatalf("タスクが無い時の表示が違います: %v %s", err, out.String())
	}
}

// {"責務":{"TestSaveProgressCountsFailures":"進み具合の表示が、失敗がある時は失敗を優先して出すことを確かめる"},
//
//	"処理":["成功2・失敗1の保存を作る","「失敗あり（成功 2/3）」と出ることを見る"]}
func TestSaveProgressCountsFailures(t *testing.T) {
	save := project.Save{Stages: []project.StageState{
		{ID: "a", Status: project.StageSucceeded}, {ID: "b", Status: project.StageSucceeded}, {ID: "c", Status: project.StageFailed},
	}}
	if got := saveProgress(save); got != "失敗あり（成功 2/3）" {
		t.Fatalf("進みの表示が違います: %s", got)
	}
}
