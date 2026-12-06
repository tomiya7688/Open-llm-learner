package cli

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"TestBenchTableRowsUnionsCases":"問題の和集合・記号（○×-）・合計が正しく並ぶことを確かめる"},
//
//	"引数":{"t":"テストの状態"},
//	"補足":"片方にしか無い問題は、もう片方の列を - にする"}
func TestBenchTableRowsUnionsCases(t *testing.T) {
	a := bench.Report{Passed: 1, Total: 2, Cases: []bench.CaseResult{{ID: "q1", Passed: true}, {ID: "q2", Passed: false}}}
	b := bench.Report{Passed: 1, Total: 1, Cases: []bench.CaseResult{{ID: "q2", Passed: true}}}
	ids, cells, totals := BenchTableRows([]bench.Report{a, b})
	if strings.Join(ids, ",") != "q1,q2" {
		t.Fatalf("問題の順が違います: %v", ids)
	}
	if strings.Join(cells["q1"], ",") != "○,-" || strings.Join(cells["q2"], ",") != "×,○" {
		t.Fatalf("記号が違います: %v", cells)
	}
	if strings.Join(totals, ",") != "1/2,1/1" {
		t.Fatalf("合計が違います: %v", totals)
	}
}

// {"責務":{"TestBenchTablePrintsMarkdownWithoutFolders":"表の列名がファイル名だけになり、絶対パスが出ないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestBenchTablePrintsMarkdownWithoutFolders(t *testing.T) {
	dir := t.TempDir()
	write := func(name string, r bench.Report) string {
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
	pa := write("base.json", bench.Report{Suite: "s", Passed: 1, Total: 1, Cases: []bench.CaseResult{{ID: "q1", Passed: true}}})
	pb := write("after.json", bench.Report{Suite: "s", Passed: 0, Total: 1, Cases: []bench.CaseResult{{ID: "q1", Passed: false}}})
	var out bytes.Buffer
	if err := BenchTable([]string{pa, pb}, &out); err != nil {
		t.Fatal(err)
	}
	got := out.String()
	if !strings.Contains(got, "| 問題 | base.json | after.json |") || !strings.Contains(got, "| q1 | ○ | × |") || !strings.Contains(got, "| 合計 | 1/1 | 0/1 |") {
		t.Fatalf("表が違います:\n%s", got)
	}
	if !strings.Contains(got, "\n| --- | --- | --- |\n") {
		t.Fatalf("区切り行が表の列数と合っていません:\n%s", got)
	}
	if strings.Contains(got, dir) {
		t.Fatalf("表に絶対パスが出ています:\n%s", got)
	}
}

// {"責務":{"TestBenchTableNeedsTwoFiles":"1つだけの指定を、エラーとして止めることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestBenchTableNeedsTwoFiles(t *testing.T) {
	if err := BenchTable([]string{"a.json"}, &bytes.Buffer{}); err == nil {
		t.Fatal("1つだけの指定を拒否していません")
	}
}

// {"責務":{"TestDisambiguateHeadersSplitsSameNames":"同じ名前の結果ファイルの列を #1・#2 で区別し、違う名前の列は変えないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestDisambiguateHeadersSplitsSameNames(t *testing.T) {
	headers := []string{"問題", "r.json", "r.json", "other.json"}
	paths := []string{"runA/r.json", "runB/r.json", "runC/other.json"}
	got := disambiguateHeaders(headers, paths)
	want := []string{"問題", "r.json#1", "r.json#2", "other.json"}
	if strings.Join(got, ",") != strings.Join(want, ",") {
		t.Fatalf("列名が違います: %v", got)
	}
}

// {"責務":{"TestBenchTableRejectsSameFileTwice":"同じ結果ファイルを2回指定すると、絶対パスを出す前に拒否することを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestBenchTableRejectsSameFileTwice(t *testing.T) {
	err := BenchTable([]string{"/work/runs/a.json", "/work/runs/a.json"}, &bytes.Buffer{})
	if err == nil || strings.Contains(err.Error(), "/work") {
		t.Fatalf("同じファイルの2回指定を拒否していません、または絶対パスが出ています: %v", err)
	}
}

// {"責務":{"TestDisambiguateHeadersKeepsEscapeOnce":"| を含む同名の列を、エスケープを二重にせず区別することを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestDisambiguateHeadersKeepsEscapeOnce(t *testing.T) {
	headers := []string{"問題", `a\|b.json`, `a\|b.json`}
	got := disambiguateHeaders(headers, []string{"x/a|b.json", "y/a|b.json"})
	if got[1] != `a\|b.json#1` || got[2] != `a\|b.json#2` {
		t.Fatalf("エスケープの扱いが違います: %v", got)
	}
}
