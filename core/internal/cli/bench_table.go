package cli

import (
	"fmt"
	"io"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"BenchTableRows":"複数の結果から、問題ごとの合否の行と合計の行を作る（表示の前段）"},
//
//	"処理":["問題の id を、最初に現れた順に並べる","各結果で、その問題の合否を ○（合格）・×（不合格）・-（その結果に無い）にする","合計の行を、各結果の合格数/問題数で作る"],
//	"引数":{"reports":"比べる結果（指定の順に列になる）"},
//	"戻り値":{"ids":"問題の id の順","cells":"問題 id ごとの、各結果の記号","totals":"各結果の合格数/問題数"},
//	"補足":"問題集が違う結果も並べられるよう、id の和集合を使う"}
func BenchTableRows(reports []bench.Report) (ids []string, cells map[string][]string, totals []string) {
	cells = map[string][]string{}
	seen := map[string]bool{}
	for _, r := range reports {
		for _, c := range r.Cases {
			if !seen[c.ID] {
				seen[c.ID] = true
				ids = append(ids, c.ID)
			}
		}
	}
	for _, id := range ids {
		row := make([]string, len(reports))
		for i, r := range reports {
			row[i] = "-"
			for _, c := range r.Cases {
				if c.ID == id {
					row[i] = "×"
					if c.Passed {
						row[i] = "○"
					}
				}
			}
		}
		cells[id] = row
	}
	for _, r := range reports {
		totals = append(totals, fmt.Sprintf("%d/%d", r.Passed, r.Total))
	}
	return ids, cells, totals
}

// {"責務":{"BenchTable":"複数の結果ファイルを読み、問題ごとの合否を1つの Markdown の表にして出す（oll bench-table）"},
//
//	"処理":["全ての結果ファイルを読む","列の名前は結果ファイルの名前（フォルダを除く）にする","問題ごとの行と合計の行を表にする"],
//	"引数":{"paths":"結果ファイルの場所（2つ以上）","stdout":"出力先"},
//	"エラー":{"error":"2つ未満・どれかを読めない"},
//	"補足":"列名はファイル名。同名の時だけ #1・#2 を付ける（フォルダの名前や絶対パスは出ない）"}
func BenchTable(paths []string, stdout io.Writer) error {
	if len(paths) < 2 {
		return fmt.Errorf("比べる結果ファイルを2つ以上指定してください")
	}
	seen := map[string]bool{}
	for _, p := range paths {
		key := filepath.Clean(p)
		if seen[key] {
			return fmt.Errorf("同じ結果ファイルを2回指定しています（%s）", filepath.Base(p))
		}
		seen[key] = true
	}
	reports := make([]bench.Report, 0, len(paths))
	headers := []string{"問題"}
	for _, p := range paths {
		r, err := LoadBenchReport(p)
		if err != nil {
			return err
		}
		reports = append(reports, r)
		headers = append(headers, mdEscape(filepath.Base(p)))
	}
	// 同じ名前のファイルが並ぶ時は、#1・#2 の番号で列を区別する（フォルダの名前は出さない）
	headers = disambiguateHeaders(headers, paths)
	// 問題集が違う結果は、同じ表に並べても比べられないので注意を出す（bench-compare と同じ扱い）
	for _, r := range reports[1:] {
		if ws := ModWarnings(reports[0], r); len(ws) > 0 {
			for _, w := range ws {
				fmt.Fprintf(stdout, "%s\n", w)
			}
			fmt.Fprintln(stdout)
		}
		if r.Suite != reports[0].Suite {
			fmt.Fprintf(stdout, "注意: 問題集が違います（%s と %s）\n\n", reports[0].Suite, r.Suite)
			break
		}
	}
	ids, cells, totals := BenchTableRows(reports)
	fmt.Fprintf(stdout, "| %s |\n", strings.Join(headers, " | "))
	fmt.Fprintf(stdout, "|%s\n", strings.Repeat(" --- |", len(headers)))
	fmt.Fprintf(stdout, "| 合計 | %s |\n", strings.Join(totals, " | "))
	for _, id := range ids {
		fmt.Fprintf(stdout, "| %s | %s |\n", mdEscape(id), strings.Join(cells[id], " | "))
	}
	return nil
}

// {"責務":{"disambiguateHeaders":"同じ名前の結果ファイルの列名に、指定の順の番号（#1・#2…）を付けて区別する"},
//
//	"処理":["列名の出現数を数える","2回以上ある名前は、出現した順に #1・#2… を付ける","1回だけの名前は変えない"],
//	"引数":{"headers":"先頭の「問題」を含む列名","paths":"結果ファイルの指定（headers[1:] と同じ順）"},
//	"戻り値":{"[]string":"区別できる列名"},
//	"補足":"フォルダの名前は使わない（利用者のフォルダ名を表に出さないため）"}
func disambiguateHeaders(headers []string, paths []string) []string {
	total := map[string]int{}
	for _, h := range headers[1:] {
		total[h]++
	}
	seen := map[string]int{}
	out := append([]string(nil), headers...)
	for i := range paths {
		name := headers[i+1]
		if total[name] < 2 {
			continue
		}
		seen[name]++
		out[i+1] = name + "#" + strconv.Itoa(seen[name])
	}
	return out
}

// {"責務":{"mdEscape":"Markdown の表の区切りになる | を、表が崩れないように逃がす"},
//
//	"引数":{"s":"表に入れる文字列"},"戻り値":{"string":"| を \\| に置いた文字列"}}
func mdEscape(s string) string {
	return strings.ReplaceAll(s, "|", "\\|")
}
