package cli

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"TestDiffBenchReports":"ベンチの2結果の差（改善・悪化・変化なし・片方だけ）が正しく分かれることを確かめる"},
//
//	"処理":["問題 a（合→不）・b（不→合）・c（合→合）・d（A のみ）・e（B のみ）を持つ2結果を作る",
//	  "改善 [b]・悪化 [a]・変化なし 1・A のみ [d]・B のみ [e] になることを見る"]}
func TestDiffBenchReports(t *testing.T) {
	a := bench.Report{Suite: "s", Total: 4, Passed: 2, Cases: []bench.CaseResult{
		{ID: "a", Passed: true}, {ID: "b", Passed: false}, {ID: "c", Passed: true}, {ID: "d", Passed: true}}}
	b := bench.Report{Suite: "s", Total: 3, Passed: 2, Cases: []bench.CaseResult{
		{ID: "a", Passed: false}, {ID: "b", Passed: true}, {ID: "c", Passed: true}, {ID: "e", Passed: true}}}
	d := DiffBenchReports(a, b)
	if !reflect.DeepEqual(d.Improved, []string{"b"}) || !reflect.DeepEqual(d.Regressed, []string{"a"}) {
		t.Fatalf("改善・悪化が違います: %+v", d)
	}
	if d.Unchanged != 1 || !reflect.DeepEqual(d.OnlyA, []string{"d"}) || !reflect.DeepEqual(d.OnlyB, []string{"e"}) {
		t.Fatalf("変化なし・片方だけが違います: %+v", d)
	}
}

// {"責務":{"TestCompareBenchFilesPrintsSummary":"結果ファイル2つを読んで差の要約を出し、読めないファイルは誤りにすることを確かめる"},
//
//	"処理":["2つの結果ファイルを書き、要約（合格の増減・改善・悪化）が出ること",
//	  "存在しないファイルは誤りになること"]}
func TestCompareBenchFilesPrintsSummary(t *testing.T) {
	dir := t.TempDir()
	write := func(name string, r bench.Report) string {
		data, err := json.Marshal(r)
		if err != nil {
			t.Fatal(err)
		}
		path := filepath.Join(dir, name)
		if err := os.WriteFile(path, data, 0o644); err != nil {
			t.Fatal(err)
		}
		return path
	}
	pa := write("a.json", bench.Report{Suite: "s", Total: 2, Passed: 1, Cases: []bench.CaseResult{{ID: "x", Passed: true}, {ID: "y"}}})
	pb := write("b.json", bench.Report{Suite: "s", Total: 2, Passed: 1, Cases: []bench.CaseResult{{ID: "x"}, {ID: "y", Passed: true}}})
	var out bytes.Buffer
	if err := CompareBenchFiles(pa, pb, &out); err != nil {
		t.Fatal(err)
	}
	got := out.String()
	if !strings.Contains(got, "合格: 1/2 → 1/2（+0）") || !strings.Contains(got, "改善: 1問 [y]") || !strings.Contains(got, "悪化: 1問 [x]") {
		t.Fatalf("要約が違います:\n%s", got)
	}
	if err := CompareBenchFiles(pa, filepath.Join(dir, "none.json"), &bytes.Buffer{}); err == nil {
		t.Fatal("存在しないファイルが通りました")
	}
}
