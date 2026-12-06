package mcpserver

import (
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestTaskToolsRequireArguments":"oll_task_list と oll_task_plan が、必須の引数が無い時に誤りを返すことを確かめる"},
//
//	"処理":["project を渡さずに一覧を呼び、誤りになること","task を渡さずに波を呼び、誤りになること"]}
func TestTaskToolsRequireArguments(t *testing.T) {
	if _, err := runTaskList(map[string]any{}); err == nil || !strings.Contains(err.Error(), "project") {
		t.Fatalf("project が無いのに一覧が通りました: %v", err)
	}
	if _, err := runTaskHistory(map[string]any{"project": "."}); err == nil || !strings.Contains(err.Error(), "task") {
		t.Fatalf("task が無いのに履歴が通りました: %v", err)
	}
	if _, err := runTaskPlan(map[string]any{"project": "."}); err == nil || !strings.Contains(err.Error(), "task") {
		t.Fatalf("task が無いのに波が通りました: %v", err)
	}
}

// {"責務":{"TestRunsToolAcceptsLimit":"oll_runs が limit を受け取り、一覧を新しい順に絞ることを確かめる"},
//
//	"処理":["3件の記録を作り、limit 2 で一覧すると古い1件が消えること"]}
func TestRunsToolAcceptsLimit(t *testing.T) {
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	base := time.Now().UTC()
	var ids []string
	for i, entry := range []string{"old", "mid", "new"} {
		at := base.Add(time.Duration(i) * time.Second)
		path, err := project.SaveRun(p, project.RunRecord{Kind: project.KindFlow, Entry: entry, Status: "succeeded", StartedAt: at, FinishedAt: at})
		if err != nil {
			t.Fatal(err)
		}
		ids = append(ids, strings.TrimSuffix(filepath.Base(path), ".json"))
	}
	out, err := runRuns(map[string]any{"project": p.Dir, "limit": float64(2)})
	if err != nil {
		t.Fatal(err)
	}
	if strings.Contains(out, ids[0]) || !strings.Contains(out, ids[2]) {
		t.Fatalf("limit 2 で新しい2件を残すはずです:\n%s", out)
	}
}

// {"責務":{"TestBenchCompareToolRequiresArguments":"oll_bench_compare が、基準・比べる側のどちらかが無い時に誤りを返すことを確かめる"},
//
//	"処理":["compare を渡さずに呼び、誤りになること"]}
func TestBenchCompareToolRequiresArguments(t *testing.T) {
	if _, err := runBenchCompare(map[string]any{"base": "a.json"}); err == nil || !strings.Contains(err.Error(), "compare") {
		t.Fatalf("compare が無いのに比較が通りました: %v", err)
	}
}
