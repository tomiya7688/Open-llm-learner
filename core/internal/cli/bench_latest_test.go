package cli

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"writeBenchReportForTest":"試験用の結果ファイルを、指定の時刻と問題集で書く"},
//
//	"引数":{"t":"テストの状態","dir":"書く先","name":"ファイル名","r":"結果"},
//	"戻り値":{"path":"書いたファイルの場所"}}
func writeBenchReportForTest(t *testing.T, dir, name string, r bench.Report) string {
	t.Helper()
	data, err := json.Marshal(r)
	if err != nil {
		t.Fatal(err)
	}
	p := filepath.Join(dir, name)
	if err := os.WriteFile(p, data, 0o644); err != nil {
		t.Fatal(err)
	}
	return p
}

// {"責務":{"TestLatestBenchPairPicksNewestTwoOfSameSuite":"同じ問題集の結果から、開始時刻が新しい2件を古い順に選ぶことを確かめる"},
//
//	"引数":{"t":"テストの状態"},
//	"補足":"別の問題集の結果は、新しくても選ばない"}
func TestLatestBenchPairPicksNewestTwoOfSameSuite(t *testing.T) {
	dir := t.TempDir()
	base := time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC)
	writeBenchReportForTest(t, dir, "old.json", bench.Report{Suite: "s", StartedAt: base, FinishedAt: base})
	writeBenchReportForTest(t, dir, "mid.json", bench.Report{Suite: "s", StartedAt: base.Add(time.Hour), FinishedAt: base.Add(time.Hour)})
	writeBenchReportForTest(t, dir, "other.json", bench.Report{Suite: "t", StartedAt: base.Add(2 * time.Hour), FinishedAt: base.Add(2 * time.Hour)})
	writeBenchReportForTest(t, dir, "new.json", bench.Report{Suite: "s", StartedAt: base.Add(3 * time.Hour), FinishedAt: base.Add(3 * time.Hour)})
	older, newer, _, err := LatestBenchPair(dir, "s")
	if err != nil {
		t.Fatal(err)
	}
	if filepath.Base(older) != "mid.json" || filepath.Base(newer) != "new.json" {
		t.Fatalf("選び方が違います: %s, %s", filepath.Base(older), filepath.Base(newer))
	}
}

// {"責務":{"TestLatestBenchPairNeedsTwo":"同じ問題集の結果が1件だけなら、比べずにエラーにすることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestLatestBenchPairNeedsTwo(t *testing.T) {
	dir := t.TempDir()
	writeBenchReportForTest(t, dir, "only.json", bench.Report{Suite: "s"})
	_, _, _, err := LatestBenchPair(dir, "s")
	if err == nil {
		t.Fatal("1件だけを比べようとしています")
	}
	if strings.Contains(err.Error(), dir) {
		t.Fatalf("エラーに絶対パスが出ています: %v", err)
	}
}

// {"責務":{"TestCompareLatestBenchPrintsWithoutFolders":"直近2回の比較が、ファイル名だけを表示し絶対パスを出さないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestCompareLatestBenchPrintsWithoutFolders(t *testing.T) {
	project := t.TempDir()
	dir := filepath.Join(project, "results", "benchmarks")
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	base := time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC)
	writeBenchReportForTest(t, dir, "a.json", bench.Report{Suite: "s", Passed: 0, Total: 1, StartedAt: base, FinishedAt: base, Cases: []bench.CaseResult{{ID: "q1", Passed: false}}})
	writeBenchReportForTest(t, dir, "b.json", bench.Report{Suite: "s", Passed: 1, Total: 1, StartedAt: base.Add(time.Hour), FinishedAt: base.Add(time.Hour), Cases: []bench.CaseResult{{ID: "q1", Passed: true}}})
	var out bytes.Buffer
	if err := CompareLatestBench(project, "s", &out); err != nil {
		t.Fatal(err)
	}
	got := out.String()
	if !strings.Contains(got, "改善: 1問") || !strings.Contains(got, "基準: a.json") {
		t.Fatalf("表示が違います:\n%s", got)
	}
	if strings.Contains(got, project) {
		t.Fatalf("表示に絶対パスが出ています:\n%s", got)
	}
}

// {"責務":{"TestLatestBenchPairOrdersByFinishedAfterResume":"再開して後に完成した結果は、完了時刻の順で新しい側に並ぶことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestLatestBenchPairOrdersByFinishedAfterResume(t *testing.T) {
	dir := t.TempDir()
	base := time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC)
	// A は10:00に始まり、再開して12:00に完成した。B は11:00に始まり、11:30に完成した。
	writeBenchReportForTest(t, dir, "a.json", bench.Report{Suite: "s", StartedAt: base, FinishedAt: base.Add(2 * time.Hour)})
	writeBenchReportForTest(t, dir, "b.json", bench.Report{Suite: "s", StartedAt: base.Add(time.Hour), FinishedAt: base.Add(90 * time.Minute)})
	older, newer, _, err := LatestBenchPair(dir, "s")
	if err != nil {
		t.Fatal(err)
	}
	if filepath.Base(older) != "b.json" || filepath.Base(newer) != "a.json" {
		t.Fatalf("完了時刻の順になっていません: %s, %s", filepath.Base(older), filepath.Base(newer))
	}
}

// {"責務":{"TestLatestBenchPairIgnoresNonResultJSON":"結果として読めないJSONは、問題集の比較を止めないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestLatestBenchPairIgnoresNonResultJSON(t *testing.T) {
	dir := t.TempDir()
	base := time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC)
	if err := os.WriteFile(filepath.Join(dir, "memo.json"), []byte("{not json"), 0o644); err != nil {
		t.Fatal(err)
	}
	writeBenchReportForTest(t, dir, "a.json", bench.Report{Suite: "s", StartedAt: base, FinishedAt: base})
	writeBenchReportForTest(t, dir, "b.json", bench.Report{Suite: "s", StartedAt: base, FinishedAt: base.Add(time.Hour)})
	_, _, skipped, err := LatestBenchPair(dir, "s")
	if err != nil {
		t.Fatalf("結果でないJSONで止まっています: %v", err)
	}
	if len(skipped) != 1 || skipped[0] != "memo.json" {
		t.Fatalf("飛ばしたファイルの名前が違います: %v", skipped)
	}
}
