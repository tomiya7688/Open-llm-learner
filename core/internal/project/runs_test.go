package project

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// {"責務":{"TestSaveRunWritesOnceAndRefusesOverwrite":"実行記録が runs/ に書かれ、同じ識別子では上書きされないことを確かめる"},
//
//	"処理":["記録を1件書き、形式名と状態を読み戻す","同じ識別子でもう一度書くと失敗する"]}
func TestSaveRunWritesOnceAndRefusesOverwrite(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	rec := RunRecord{ID: "run-1", Entry: "default", Status: "succeeded",
		StartedAt: time.Date(2026, 12, 5, 1, 2, 3, 0, time.UTC), FinishedAt: time.Now().UTC(),
		Nodes: map[string]string{"start": "succeeded"}, Output: map[string]any{"text": "hi"}}
	path, err := SaveRun(p, rec)
	if err != nil {
		t.Fatal(err)
	}
	if filepath.Dir(path) != filepath.Join(p.Dir, "runs") {
		t.Fatalf("保存先が runs/ ではありません: %s", path)
	}
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	var back RunRecord
	if err := json.Unmarshal(data, &back); err != nil {
		t.Fatal(err)
	}
	if back.Format != RunFormat || back.FormatVersion != RunFormatVersion || back.Status != "succeeded" || back.Output["text"] != "hi" {
		t.Fatalf("読み戻した記録が違います: %+v", back)
	}
	if _, err := SaveRun(p, rec); err == nil {
		t.Fatal("同じ識別子で上書きしてはいけません")
	}
}

// {"責務":{"TestSaveRunMakesSafeIDFromTime":"識別子が無い時、時刻から安全な名前を作ることを確かめる"},
//
//	"処理":["識別子を空にして保存し、ファイル名に / などが入らないことを見る"]}
func TestSaveRunMakesSafeIDFromTime(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	path, err := SaveRun(p, RunRecord{Entry: "default", Status: "failed", Error: "x",
		StartedAt: time.Date(2026, 1, 2, 3, 4, 5, 0, time.UTC)})
	if err != nil {
		t.Fatal(err)
	}
	if filepath.Base(path) != "20260102-030405.000.json" {
		t.Fatalf("ファイル名 = %s", filepath.Base(path))
	}
}

// {"責務":{"TestListRunsSortsAndLoadsOne":"実行記録の一覧が識別子順に並び、1件を識別子で読めることを確かめる"},
//
//	"処理":["記録を2件書く（後の識別子を先に書く）","一覧が識別子順になり、LoadRunで1件読めることを見る"]}
func TestListRunsSortsAndLoadsOne(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if recs, err := ListRuns(p); err != nil || len(recs) != 0 {
		t.Fatalf("記録の無い時は空のはずです: %v %v", recs, err)
	}
	for _, id := range []string{"run-b", "run-a"} {
		if _, err := SaveRun(p, RunRecord{ID: id, Entry: "default", Status: "succeeded"}); err != nil {
			t.Fatal(err)
		}
	}
	recs, err := ListRuns(p)
	if err != nil {
		t.Fatal(err)
	}
	if len(recs) != 2 || recs[0].ID != "run-a" || recs[1].ID != "run-b" {
		t.Fatalf("一覧 = %+v", recs)
	}
	one, err := LoadRun(p, "run-b")
	if err != nil || one.ID != "run-b" {
		t.Fatalf("LoadRun = %+v %v", one, err)
	}
	if _, err := LoadRun(p, "missing"); err == nil {
		t.Fatal("無い記録の読込は失敗するはずです")
	}
}

// {"責務":{"TestSaveRunAvoidsSameMillisecondName":"同じ時刻から作られた識別子が重ならず、番号を付けて両方残ることを確かめる"},
//
//	"処理":["同じ開始時刻の記録を2件保存する","2件とも別の名前で残り、2件目は番号が付くことを見る"]}
func TestSaveRunAvoidsSameMillisecondName(t *testing.T) {
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	at := time.Date(2026, 12, 5, 1, 2, 3, 4_000_000, time.UTC)
	first, err := SaveRun(p, RunRecord{Kind: KindFlow, StartedAt: at})
	if err != nil {
		t.Fatal(err)
	}
	second, err := SaveRun(p, RunRecord{Kind: KindFlow, StartedAt: at})
	if err != nil {
		t.Fatalf("同じ時刻の2件目が保存できません: %v", err)
	}
	if first == second || !strings.HasSuffix(second, "-2.json") {
		t.Fatalf("2件目の名前が重なったか番号が無い: %s / %s", first, second)
	}
}
