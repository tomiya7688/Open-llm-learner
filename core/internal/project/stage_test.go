package project

import (
	"errors"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"writeTask":"試験用のタスク定義ファイルを tasks/ に書く"},
//
//	"引数":{"t":"試験の枠","p":"Project","id":"タスクの識別子","body":"タスクのJSON"}}
func writeTask(t *testing.T, p *Project, id, body string) {
	t.Helper()
	dir := filepath.Join(p.Dir, tasksDir)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, id+".task.json"), []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
}

// {"責務":{"TestLoadTaskChecksShapeAndEntries":"タスク定義の形式・段階・入口・識別子の誤りが拒否され、正しい定義は読めることを確かめる"},
//
//	"処理":["正しい定義を読む","形式名・版・識別子が違うものを拒否する","段階が空・id が重複・入口が無いものを拒否する"]}
func TestLoadTaskChecksShapeAndEntries(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"a": "flows/a.flow.json"}
	ok := `{"format":"open-llm-learner.task","format_version":"1","id":"t1",
		"stages":[{"id":"one","entry":"a"},{"id":"two","entry":"a"}]}`
	writeTask(t, p, "t1", ok)
	task, err := p.LoadTask("t1")
	if err != nil || len(task.Stages) != 2 {
		t.Fatalf("正しい定義が読めません: %v", err)
	}

	bad := map[string]string{
		"形式が違う":  `{"format":"other","format_version":"1","id":"bad","stages":[{"id":"one","entry":"a"}]}`,
		"版が違う":   `{"format":"open-llm-learner.task","format_version":"2","id":"bad","stages":[{"id":"one","entry":"a"}]}`,
		"id が違う": `{"format":"open-llm-learner.task","format_version":"1","id":"other","stages":[{"id":"one","entry":"a"}]}`,
		"段階が空":   `{"format":"open-llm-learner.task","format_version":"1","id":"bad","stages":[]}`,
		"id が重複": `{"format":"open-llm-learner.task","format_version":"1","id":"bad","stages":[{"id":"one","entry":"a"},{"id":"one","entry":"a"}]}`,
		"入口が無い":  `{"format":"open-llm-learner.task","format_version":"1","id":"bad","stages":[{"id":"one","entry":"zz"}]}`,
	}
	for name, body := range bad {
		writeTask(t, p, "bad", body)
		if _, err := p.LoadTask("bad"); !errors.Is(err, ErrInvalid) {
			t.Errorf("%s: 拒否されませんでした: %v", name, err)
		}
	}
	if _, err := p.LoadTask("../escape"); !errors.Is(err, ErrInvalid) {
		t.Fatalf("危険な識別子が拒否されません: %v", err)
	}
}

// {"責務":{"TestSaveRoundTripAndList":"保存の書込みと読込みが往復し、一覧に出ること、無い保存は ok=false になることを確かめる"},
//
//	"処理":["保存が無い時は ok=false を返す","NewSave で作って書き、読み直す","保存の一覧に出る"]}
func TestSaveRoundTripAndList(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"a": "flows/a.flow.json"}
	task := Task{ID: "t1", Stages: []Stage{{ID: "one", Entry: "a"}}}
	if _, ok, err := p.LoadSave("t1"); err != nil || ok {
		t.Fatalf("保存が無いのに ok になりました: ok=%v err=%v", ok, err)
	}
	save := NewSave(task, map[string]any{"text": "hi"})
	if err := p.WriteSave(save); err != nil {
		t.Fatal(err)
	}
	got, ok, err := p.LoadSave("t1")
	if err != nil || !ok {
		t.Fatalf("保存が読めません: ok=%v err=%v", ok, err)
	}
	if got.Format != SaveFormat || got.Input["text"] != "hi" || len(got.Stages) != 1 || got.Stages[0].Status != StagePending {
		t.Fatalf("保存の内容が違います: %+v", got)
	}
	ids, err := p.ListSaves()
	if err != nil || len(ids) != 1 || ids[0] != "t1" {
		t.Fatalf("保存の一覧が違います: %v %v", ids, err)
	}
}
