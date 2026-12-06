package cli

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"sort"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"BenchDiff":"2回のベンチマーク結果の差を表す（問題ごとの改善・悪化・変化なし・片方だけ）"},
//
//	"フィールド":{"Suite":"問題集のid（Aの値）","TotalA・PassedA・TotalB・PassedB":"両方の問題数と合格数",
//	  "Improved":"Aで不合格、Bで合格の問題","Regressed":"Aで合格、Bで不合格の問題","Unchanged":"合否が同じ問題の数",
//	  "OnlyA・OnlyB":"片方の結果にだけある問題"}}
type BenchDiff struct {
	Suite               string
	TotalA, PassedA     int
	TotalB, PassedB     int
	Improved, Regressed []string
	Unchanged           int
	OnlyA, OnlyB        []string
}

// {"責務":{"DiffBenchReports":"2つの結果を問題の id で対応させ、合否の差を求める"},
//
//	"処理":["問題を id で対応させる","合否の組合せで改善・悪化・変化なしに分ける","片方にだけある id を分けて並べる（名前順）"],
//	"引数":{"a":"1つ目の結果（基準）","b":"2つ目の結果"},"戻り値":{"d":"差"}}
func DiffBenchReports(a, b bench.Report) BenchDiff {
	d := BenchDiff{Suite: a.Suite, TotalA: a.Total, PassedA: a.Passed, TotalB: b.Total, PassedB: b.Passed}
	passA := map[string]bool{}
	for _, c := range a.Cases {
		passA[c.ID] = c.Passed
	}
	seenB := map[string]bool{}
	for _, c := range b.Cases {
		seenB[c.ID] = true
		before, ok := passA[c.ID]
		switch {
		case !ok:
			d.OnlyB = append(d.OnlyB, c.ID)
		case before == c.Passed:
			d.Unchanged++
		case c.Passed:
			d.Improved = append(d.Improved, c.ID)
		default:
			d.Regressed = append(d.Regressed, c.ID)
		}
	}
	for id := range passA {
		if !seenB[id] {
			d.OnlyA = append(d.OnlyA, id)
		}
	}
	for _, s := range [][]string{d.Improved, d.Regressed, d.OnlyA, d.OnlyB} {
		sort.Strings(s)
	}
	return d
}

// {"責務":{"LoadBenchReport":"ベンチマークの結果ファイル（JSON）を読む"},
//
//	"引数":{"path":"結果ファイルのパス"},"戻り値":{"r":"結果"},"エラー":{"error":"読めない・JSONとして読めない"}}
func LoadBenchReport(path string) (bench.Report, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return bench.Report{}, err
	}
	var r bench.Report
	if err := json.Unmarshal(data, &r); err != nil {
		return bench.Report{}, fmt.Errorf("結果ファイル %s をJSONとして読めません: %w", path, err)
	}
	return r, nil
}

// {"責務":{"CompareBenchFiles":"2つの結果ファイルを比べ、差を表示する（oll bench-compare）"},
//
//	"処理":["両方を読む","問題集の id が違う時は、そのまま比べつつ注意を付ける","差を表示する"],
//	"引数":{"pathA":"基準の結果ファイル","pathB":"比べる結果ファイル","stdout":"出力先"},
//	"エラー":{"error":"どちらかを読めない"}}
func CompareBenchFiles(pathA, pathB string, stdout io.Writer) error {
	a, err := LoadBenchReport(pathA)
	if err != nil {
		return err
	}
	b, err := LoadBenchReport(pathB)
	if err != nil {
		return err
	}
	d := DiffBenchReports(a, b)
	if a.Suite != b.Suite {
		fmt.Fprintf(stdout, "注意: 問題集が違います（%s と %s）\n", a.Suite, b.Suite)
	}
	if ModWarning(a, b) != "" {
		fmt.Fprintln(stdout, ModWarning(a, b))
	}
	fmt.Fprintf(stdout, "合格: %d/%d → %d/%d（%+d）\n", d.PassedA, d.TotalA, d.PassedB, d.TotalB, d.PassedB-d.PassedA)
	fmt.Fprintf(stdout, "改善: %d問 %v\n", len(d.Improved), d.Improved)
	fmt.Fprintf(stdout, "悪化: %d問 %v\n", len(d.Regressed), d.Regressed)
	fmt.Fprintf(stdout, "変化なし: %d問\n", d.Unchanged)
	if len(d.OnlyA)+len(d.OnlyB) > 0 {
		fmt.Fprintf(stdout, "片方だけ: A のみ %v・B のみ %v\n", d.OnlyA, d.OnlyB)
	}
	return nil
}
