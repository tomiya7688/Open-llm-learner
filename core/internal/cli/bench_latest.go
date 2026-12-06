package cli

import (
	"fmt"
	"io"
	"os"
	"path/filepath"
	"sort"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"LatestBenchPair":"結果フォルダから、同じ問題集の結果のうち新しい2件を選ぶ（前回との比較用）"},
//
//	"処理":["フォルダの *.json を読み、問題集の id が一致するものだけ残す（読めないファイルは別の用途のものとして飛ばす）","完了時刻（同じ時刻なら名前）の順に並べる","末尾の2件を、古い（基準）と新しい（比べる）として返す"],
//	"引数":{"dir":"結果フォルダ（例 results/benchmarks）","suite":"問題集の id"},
//	"戻り値":{"older":"基準にする古い結果ファイル","newer":"比べる新しい結果ファイル","skipped":"結果として読めずに飛ばしたファイル名"},
//	"エラー":{"error":"読めないファイルがある・同じ問題集の結果が2件未満",
//	  "補足":"エラーには絶対パスを出さず、ファイル名だけを出す"}}
func LatestBenchPair(dir, suite string) (older, newer string, skipped []string, err error) {
	paths, err := filepath.Glob(filepath.Join(dir, "*.json"))
	if err != nil {
		return "", "", nil, err
	}
	type entry struct {
		path string
		r    bench.Report
	}
	var found []entry
	for _, p := range paths {
		r, err := LoadBenchReport(p)
		if err != nil {
			// 結果として読めないJSON（メモなど）は、この問題集の結果ではないので飛ばし、名前だけを返す
			skipped = append(skipped, filepath.Base(p))
			continue
		}
		if r.Suite == suite {
			found = append(found, entry{path: p, r: r})
		}
	}
	if len(found) < 2 {
		return "", "", skipped, fmt.Errorf("問題集 %s の結果が %d 件です。比べるには2件以上必要です（%s）", suite, len(found), filepath.Base(dir))
	}
	sort.Slice(found, func(i, j int) bool {
		// 再開した結果は開始時刻が古いままなので、完了時刻で並べる
		if !found[i].r.FinishedAt.Equal(found[j].r.FinishedAt) {
			return found[i].r.FinishedAt.Before(found[j].r.FinishedAt)
		}
		return found[i].path < found[j].path
	})
	n := len(found)
	return found[n-2].path, found[n-1].path, skipped, nil
}

// {"責務":{"CompareLatestBench":"プロジェクトの結果フォルダから、同じ問題集の直近2回を選んで比べる（oll bench-compare --latest）"},
//
//	"処理":["プロジェクトフォルダの results/benchmarks を決める","LatestBenchPair で直近2件を選ぶ（飛ばしたファイルは注意として出す）","CompareBenchFiles で差を表示する"],
//	"引数":{"projectDir":"プロジェクトのフォルダ","suite":"問題集の id","stdout":"出力先"},
//	"エラー":{"error":"フォルダが無い・結果が2件未満・読めない"},
//	"補足":"表示は CompareBenchFiles と同じで、基準と比べる側の順は完了時刻の古い順"}
func CompareLatestBench(projectDir, suite string, stdout io.Writer) error {
	info, err := os.Stat(projectDir)
	if err != nil || !info.IsDir() {
		return fmt.Errorf("プロジェクトのフォルダがありません: %s", filepath.Base(projectDir))
	}
	dir := filepath.Join(projectDir, "results", "benchmarks")
	older, newer, skipped, err := LatestBenchPair(dir, suite)
	if err != nil {
		return err
	}
	if len(skipped) > 0 {
		fmt.Fprintf(stdout, "注意: 結果として読めないファイルを飛ばしました: %v\n", skipped)
	}
	fmt.Fprintf(stdout, "基準: %s\n比べる: %s\n", filepath.Base(older), filepath.Base(newer))
	return CompareBenchFiles(older, newer, stdout)
}
