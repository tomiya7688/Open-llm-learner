package cli

import (
	"fmt"
	"io"
	"path/filepath"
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
//	"補足":"列名はファイル名。同名の時だけ親フォルダの名前を足す（絶対パスは出ない）"}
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
	// 同じ名前のファイルが並ぶ時は、親フォルダの名前も付けて列を区別する（絶対パスは出さない）
	headers = disambiguateHeaders(headers, paths)
	// 問題集が違う結果は、同じ表に並べても比べられないので注意を出す（bench-compare と同じ扱い）
	for _, r := range reports[1:] {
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

// {"責務":{"disambiguateHeaders":"同じ名前の結果ファイルの列名を、列名が全て違うまで親フォルダの名前で区別する"},
//
//	"処理":["列名の出現数を数える","重なる列は、ファイル名に親フォルダを1段ずつ足して名前を伸ばす","重なりが無くなるまで繰り返す（上限あり）"],
//	"引数":{"headers":"先頭の「問題」を含む列名","paths":"結果ファイルの指定（headers[1:] と同じ順）"},
//	"戻り値":{"[]string":"区別できる列名（Markdown の | は逃がしてある）"},
//	"補足":"親フォルダの名前は指定のとおりの相対名で、絶対パスは出さない"}
func disambiguateHeaders(headers []string, paths []string) []string {
	depth := make([]int, len(paths))
	for i := range depth {
		depth[i] = 1
	}
	labels := make([]string, len(paths))
	for iter := 0; iter < 8; iter++ {
		count := map[string]int{}
		for i, p := range paths {
			labels[i] = relativeSuffix(p, depth[i])
			count[labels[i]]++
		}
		again := false
		for i := range paths {
			if count[labels[i]] > 1 {
				depth[i]++
				again = true
			}
		}
		if !again {
			break
		}
	}
	out := append([]string(nil), headers...)
	for i := range paths {
		// 重ならない列は、ファイル名のまま（従来どおり）
		if depth[i] > 1 {
			out[i+1] = mdEscape(labels[i])
		}
	}
	return out
}

// {"責務":{"relativeSuffix":"パスの末尾から、指定の段数（ファイル名を含む）の名前を作る"},
//
//	"引数":{"p":"結果ファイルのパス","depth":"ファイル名を含めた段数（1ならファイル名だけ）"},
//	"戻り値":{"string":"末尾の名前（区切りは /）"}}
func relativeSuffix(p string, depth int) string {
	parts := []string{}
	for _, part := range strings.Split(filepath.ToSlash(filepath.Clean(p)), "/") {
		if part != "" {
			parts = append(parts, part)
		}
	}
	if depth > len(parts) {
		depth = len(parts)
	}
	return strings.Join(parts[len(parts)-depth:], "/")
}

// {"責務":{"mdEscape":"Markdown の表の区切りになる | を、表が崩れないように逃がす"},
//
//	"引数":{"s":"表に入れる文字列"},"戻り値":{"string":"| を \\| に置いた文字列"}}
func mdEscape(s string) string {
	return strings.ReplaceAll(s, "|", "\\|")
}
