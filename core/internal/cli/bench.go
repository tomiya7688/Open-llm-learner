package cli

import (
	"context"
	"flag"
	"fmt"
	"io"
	"path/filepath"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"BenchOptions":"oll bench の指定を表す"},
//
//	"フィールド":{"ProjectDir":"Projectのフォルダ","SuitePath":"ベンチマーク定義のファイル","Capability":"問題を解かせる能力名",
//	  "UserMods":"利用者のMOD置き場（空可）","OfficialMods":"公式MODの場所（空可）","Timeout":"全体の制限時間"}}
type BenchOptions struct {
	ProjectDir   string
	SuitePath    string
	Capability   string
	UserMods     string
	OfficialMods string
	Timeout      time.Duration
}

// {"責務":{"ParseBenchArgs":"oll bench の引数を読み取り、指定にする"},
//
//	"処理":["フラグを読む（--suite・--capability・--user-mods・--official-mods・--timeout）",
//	  "位置引数はProjectのフォルダ1つ","--suite は必須"],
//	"引数":{"args":"コマンドライン引数（bench の後ろ）","stderr":"使い方の表示先"},
//	"戻り値":{"opts":"指定","err":"引数の誤り"}}
func ParseBenchArgs(args []string, stderr io.Writer) (BenchOptions, error) {
	fs := flag.NewFlagSet("bench", flag.ContinueOnError)
	fs.SetOutput(stderr)
	suite := fs.String("suite", "", "ベンチマーク定義のファイル（必須）")
	capability := fs.String("capability", "llm.chat", "問題を解かせる能力名")
	userMods := fs.String("user-mods", "", "利用者のMOD置き場")
	officialMods := fs.String("official-mods", "", "公式MODの場所")
	timeout := fs.Duration("timeout", 30*time.Minute, "全体の制限時間")
	if err := fs.Parse(args); err != nil {
		return BenchOptions{}, err
	}
	if fs.NArg() != 1 {
		return BenchOptions{}, fmt.Errorf("Projectのフォルダを1つ指定してください（例: oll bench --suite suite.json ./myproject）")
	}
	if *suite == "" {
		return BenchOptions{}, fmt.Errorf("--suite でベンチマーク定義のファイルを指定してください")
	}
	return BenchOptions{ProjectDir: fs.Arg(0), SuitePath: *suite, Capability: *capability,
		UserMods: *userMods, OfficialMods: *officialMods, Timeout: *timeout}, nil
}

// {"責務":{"RunBench":"定義の問題を能力で解かせて採点し、結果を results/benchmarks に保存して概要を表示する"},
//
//	"処理":["定義を読んで検査する","Projectを開き、MODを準備する","能力が束縛されているかを確かめる",
//	  "全問題を実行して採点する（不合格は結果として記録し、失敗にはしない）","結果を保存し、合格数と保存先を表示する"],
//	"引数":{"opts":"指定","stdout":"概要の出力先"},
//	"戻り値":{"err":"定義・Project・束縛・保存の失敗（個々の問題の不合格は含まない）"},
//	"副作用":"results/benchmarks に JSON を1つ作る"}
func RunBench(opts BenchOptions, stdout io.Writer) error {
	s, err := bench.Load(opts.SuitePath)
	if err != nil {
		return err
	}
	p, h, err := openHost(opts.ProjectDir, opts.UserMods, opts.OfficialMods)
	if err != nil {
		return err
	}
	defer h.Shutdown()
	if _, ok := p.Capabilities[opts.Capability]; !ok {
		return fmt.Errorf("能力 %q が project.json に束縛されていません", opts.Capability)
	}
	ctx, cancel := context.WithTimeout(context.Background(), opts.Timeout)
	defer cancel()
	r := bench.Run(ctx, hostInvoker{h}, s, opts.Capability)
	path, err := bench.WriteReport(filepath.Join(p.Dir, "results", "benchmarks"), r)
	if err != nil {
		return err
	}
	fmt.Fprintf(stdout, "合格 %d / %d\n", r.Passed, r.Total)
	for _, c := range r.Cases {
		if !c.Passed {
			fmt.Fprintf(stdout, "  不合格: %s（%s）\n", c.ID, c.Reason)
		}
	}
	fmt.Fprintf(stdout, "結果: %s\n", path)
	return nil
}
