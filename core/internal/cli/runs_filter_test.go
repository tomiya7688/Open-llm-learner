package cli

import (
	"bytes"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestListRunsFilteredByTaskAndStage":"oll runs の絞り込み（--task・--stage）が、一致する記録だけを出すことを確かめる"},
//
//	"処理":["タスクと段階の違う記録を3件作る","task だけで絞ると2件、task と stage で絞ると1件になることを見る",
//	  "識別子を指定した時は絞り込みを使わず1件を出すことを見る","合う記録が無ければ「記録はありません」と出すことを見る"]}
func TestListRunsFilteredByTaskAndStage(t *testing.T) {
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	now := time.Now().UTC()
	recs := []project.RunRecord{
		{Kind: project.KindFlow, Entry: "a", Task: "two", Stage: "first", Status: "succeeded", StartedAt: now, FinishedAt: now},
		{Kind: project.KindFlow, Entry: "b", Task: "two", Stage: "second", Status: "failed", StartedAt: now, FinishedAt: now},
		{Kind: project.KindFlow, Entry: "a", Task: "other", Stage: "first", Status: "succeeded", StartedAt: now, FinishedAt: now},
	}
	var ids []string
	for _, r := range recs {
		path, err := project.SaveRun(p, r)
		if err != nil {
			t.Fatal(err)
		}
		ids = append(ids, strings.TrimSuffix(filepath.Base(path), ".json"))
	}

	count := func(out string) int {
		n := 0
		// 行の先頭の語（識別子）が完全に一致するものだけを数える（接尾辞の付いた識別子と混ざらないように）。
		for _, line := range strings.Split(out, "\n") {
			fields := strings.Fields(line)
			if len(fields) == 0 {
				continue
			}
			for _, id := range ids {
				if fields[0] == id {
					n++
				}
			}
		}
		return n
	}

	var out bytes.Buffer
	if err := ListRunsFiltered(p.Dir, "", RunFilter{Task: "two"}, &out); err != nil {
		t.Fatal(err)
	}
	if n := count(out.String()); n != 2 {
		t.Fatalf("task で絞ると2件のはずです: %d件\n%s", n, out.String())
	}

	out.Reset()
	if err := ListRunsFiltered(p.Dir, "", RunFilter{Task: "two", Stage: "second"}, &out); err != nil {
		t.Fatal(err)
	}
	if n := count(out.String()); n != 1 || !strings.Contains(out.String(), "failed") {
		t.Fatalf("task と stage で絞ると1件（failed）のはずです: %d件\n%s", n, out.String())
	}

	out.Reset()
	if err := ListRunsFiltered(p.Dir, ids[2], RunFilter{Task: "two"}, &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), `"task": "other"`) {
		t.Fatalf("識別子指定では絞り込みを使わないはずです: %s", out.String())
	}

	out.Reset()
	if err := ListRunsFiltered(p.Dir, "", RunFilter{Task: "none"}, &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), "記録はありません") {
		t.Fatalf("合う記録が無い時の表示が違います: %s", out.String())
	}
}

// {"責務":{"TestParseRunsArgs":"oll runs の引数の読み方（フラグと位置引数）を確かめる"},
//
//	"処理":["フラグ付きで読めること","位置引数が無い時は誤りになること"]}
func TestParseRunsArgs(t *testing.T) {
	dir, id, f, err := ParseRunsArgs([]string{"--task", "two", "--stage", "first", "./proj", "run-1"}, &bytes.Buffer{})
	if err != nil || dir != "./proj" || id != "run-1" || f.Task != "two" || f.Stage != "first" {
		t.Fatalf("読み方が違います: %q %q %+v %v", dir, id, f, err)
	}
	if _, _, _, err := ParseRunsArgs([]string{"--task", "two"}, &bytes.Buffer{}); err == nil {
		t.Fatal("プロジェクトの指定が無いのに通りました")
	}
}

// {"責務":{"TestListRunsLimitKeepsNewest":"oll runs --limit が、新しい順に指定の件数だけ残すことを確かめる"},
//
//	"処理":["3件の記録を作り、--limit 2 で一覧すると、古い1件が消えること","limit が無い時は全部出ること"]}
func TestListRunsLimitKeepsNewest(t *testing.T) {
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
	var out bytes.Buffer
	if err := ListRunsFiltered(p.Dir, "", RunFilter{Limit: 2}, &out); err != nil {
		t.Fatal(err)
	}
	if strings.Contains(out.String(), ids[0]) || !strings.Contains(out.String(), ids[2]) {
		t.Fatalf("--limit 2 は新しい2件を残すはずです:\n%s", out.String())
	}
	out.Reset()
	if err := ListRunsFiltered(p.Dir, "", RunFilter{}, &out); err != nil || !strings.Contains(out.String(), ids[0]) {
		t.Fatalf("limit 無しで全部出ません: %v\n%s", err, out.String())
	}
}

// {"責務":{"TestRunsTableShowsTaskAndStage":"oll runs の表に タスク・段階 の列が出て、空の欄は「-」になることを確かめる"},
//
//	"処理":["タスクと段階の付いた記録と、付かない記録を作り、表の見出しと欄を見る"]}
func TestRunsTableShowsTaskAndStage(t *testing.T) {
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	now := time.Now().UTC()
	if _, err := project.SaveRun(p, project.RunRecord{Kind: project.KindFlow, Entry: "a", Task: "two", Stage: "first", Status: "succeeded", StartedAt: now, FinishedAt: now}); err != nil {
		t.Fatal(err)
	}
	if _, err := project.SaveRun(p, project.RunRecord{Kind: project.KindFlow, Entry: "b", Status: "succeeded", StartedAt: now.Add(time.Second), FinishedAt: now}); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	if err := ListRunsFiltered(p.Dir, "", RunFilter{}, &out); err != nil {
		t.Fatal(err)
	}
	lines := strings.Split(strings.TrimSpace(out.String()), "\n")
	if !strings.Contains(lines[0], "タスク") || !strings.Contains(lines[0], "段階") {
		t.Fatalf("見出しに タスク・段階 がありません: %q", lines[0])
	}
	if !strings.Contains(out.String(), "two") || !strings.Contains(out.String(), " - ") {
		t.Fatalf("タスクと段階の欄が出ていません（空の欄は - のはず）:\n%s", out.String())
	}
}
