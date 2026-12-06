package cli

import (
	"context"
	"flag"
	"fmt"
	"io"
	"path/filepath"
	"strings"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"BenchOptions":"oll bench の指定を表す"},
//
//	"フィールド":{"ProjectDir":"Projectのフォルダ","SuitePaths":"ベンチマーク定義のファイル（1つ以上。順に実行する）","Capability":"問題を解かせる能力名",
//	  "UserMods":"利用者のMOD置き場（空可）","OfficialMods":"公式MODの場所（空可）","Timeout":"全体の制限時間"}}
type BenchOptions struct {
	ProjectDir   string
	SuitePaths   []string
	Capability   string
	UserMods     string
	OfficialMods string
	Timeout      time.Duration
	ResumePath   string
	// judge の採点に使う能力名（既定 llm.judge）。定義に judge の問題が無ければ使わない
	JudgeCapability string
	// 成果物（基底モデル）のプリセット（任意）と、同時に解く問題の数（1以上）
	PresetPath string
	Parallel   int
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
	var suites []string
	fs.Func("suite", "ベンチマーク定義のファイル（必須。繰り返して複数指定すると、順に実行する）", func(v string) error {
		// 空の指定や同じ定義の重複は、実行前に拒否する。
		if v == "" {
			return fmt.Errorf("--suite には定義ファイルの場所を指定してください")
		}
		for _, s := range suites {
			if s == v {
				return fmt.Errorf("--suite %s が重複しています", v)
			}
		}
		suites = append(suites, v)
		return nil
	})
	capability := fs.String("capability", "llm.chat", "問題を解かせる能力名")
	userMods := fs.String("user-mods", "", "利用者のMOD置き場")
	officialMods := fs.String("official-mods", "", "公式MODの場所")
	timeout := fs.Duration("timeout", 30*time.Minute, "全体の制限時間")
	judgeCapability := fs.String("judge-capability", "llm.judge", "judge の採点に使う判定の能力名（定義に judge の問題がある時だけ使う）")
	resume := fs.String("resume", "", "制限時間で止まった途中結果（results/benchmarks/partial の JSON）。続きから解く。--suite は1つだけ")
	preset := fs.String("preset", "", "成果物（基底モデル）のプリセット（*.model-preset.json）。結果に id と sha256 を記録する（任意）")
	parallel := fs.Int("parallel", 1, "同時に解く問題の数（1〜16）。呼出し先のMODが同時の呼出しに対応している時だけ 2 以上にする")
	if err := fs.Parse(args); err != nil {
		return BenchOptions{}, err
	}
	if fs.NArg() != 1 {
		return BenchOptions{}, fmt.Errorf("Projectのフォルダを1つ指定してください（例: oll bench --suite suite.json ./myproject）")
	}
	if len(suites) == 0 {
		return BenchOptions{}, fmt.Errorf("--suite でベンチマーク定義のファイルを指定してください")
	}
	if *resume != "" && len(suites) != 1 {
		return BenchOptions{}, fmt.Errorf("--resume は --suite を1つだけ指定して使います")
	}
	if *parallel < 1 || *parallel > 16 {
		return BenchOptions{}, fmt.Errorf("--parallel は 1 から 16 の数で指定してください")
	}
	if *parallel > 1 {
		// 今の MOD は呼出しを直列にするので、並列にしても速くならない。所要時間は待ち時間を含む
		fmt.Fprintln(stderr, "注意: 今のMODは呼出しを直列にするため、--parallel は速度を上げません（所要時間は待ち時間を含みます）")
	}
	return BenchOptions{ProjectDir: fs.Arg(0), SuitePaths: suites, Capability: *capability,
		UserMods: *userMods, OfficialMods: *officialMods, Timeout: *timeout, ResumePath: *resume,
		JudgeCapability: *judgeCapability, PresetPath: *preset, Parallel: *parallel}, nil
}

// {"責務":{"RunBench":"定義の問題を能力で解かせて採点し、結果を results/benchmarks に保存して概要を表示する"},
//
//	"処理":["全定義を読んで検査する","Projectを開き、MODを準備する","能力が束縛されているかを確かめる",
//	  "実行の前に、要約（digest）が無い MOD・project.json に無い MOD の注意を出す",
//	  "定義を順に実行する（制限時間を過ぎていれば、次の定義を実行せずに止まる）",
//	  "定義ごとに採点し、結果を保存して合格数と保存先を表示する","定義が複数なら全体の合計を表示する"],
//	"引数":{"opts":"指定","stdout":"概要の出力先"},
//	"戻り値":{"err":"定義・Project・束縛・保存・制限時間切れの失敗（個々の問題の不合格は含まない）"},
//	"副作用":"定義の数だけ results/benchmarks に JSON を作り、それぞれ runs/ に実行記録を残す。要約の注意を stdout に出す"}
func RunBench(opts BenchOptions, stdout io.Writer) error {
	// 先に全ての定義を読んで検査する（1つでも誤りがあれば、何も解かせずに止まる）。
	suites := make([]bench.Suite, 0, len(opts.SuitePaths))
	for _, path := range opts.SuitePaths {
		s, err := bench.Load(path)
		if err != nil {
			return fmt.Errorf("%s: %w", path, err)
		}
		suites = append(suites, s)
	}
	// 同じ id の定義は結果ファイルの名前が重なるため、実行前に拒否する。
	seenIDs := map[string]bool{}
	for _, s := range suites {
		if seenIDs[s.ID] {
			return fmt.Errorf("定義 id %q が重複しています（同じ定義を2回指定していないか確かめてください）", s.ID)
		}
		seenIDs[s.ID] = true
	}
	p, h, err := openHost(opts.ProjectDir, opts.UserMods, opts.OfficialMods)
	if err != nil {
		return err
	}
	defer h.Shutdown()
	bind, ok := p.Capabilities[opts.Capability]
	if !ok {
		return fmt.Errorf("能力 %q が project.json に束縛されていません", opts.Capability)
	}
	// judge の問題がある定義は、判定の能力も束縛されている必要がある（解かせる前に確かめる）。
	judgeMod := ""
	anyJudge := anyHasJudgeCase(suites)
	for _, s := range suites {
		if !hasJudgeCase(s) {
			continue
		}
		jb, ok := p.Capabilities[opts.JudgeCapability]
		if !ok {
			return fmt.Errorf("判定の能力 %q が project.json に束縛されていません（定義 %s は judge の問題を含みます）", opts.JudgeCapability, s.ID)
		}
		judgeMod = jb.Mod
	}
	// 途中結果から再開する時は、定義は1つだけにする（CLI を通らない呼出しでも同じ検査にする）
	if opts.ResumePath != "" && len(suites) != 1 {
		return fmt.Errorf("--resume は --suite を1つだけ指定して使います")
	}
	// 成果物のプリセットがあれば、id と要約を読む（結果への記録と、再開の確認に使う）
	artifactID, artifactDigest := "", ""
	if opts.PresetPath != "" {
		artifactID, artifactDigest, err = loadArtifact(opts.PresetPath)
		if err != nil {
			return err
		}
	}
	// 途中結果から再開する時は、その結果を読んで定義と能力を確かめる
	var prior *bench.Report
	if opts.ResumePath != "" {
		r, err := LoadBenchReport(opts.ResumePath)
		if err != nil {
			return err
		}
		if err := bench.CheckResume(suites[0], opts.Capability, r); err != nil {
			return err
		}
		// 途中結果と今の MOD（id と digest）が違えば、混ざった結果になるので止まる
		want := modsForRun(p, bind.Mod, judgeMod, hasJudgeCase(suites[0]))
		want.Artifact, want.ArtifactDigest = artifactID, artifactDigest
		if err := checkResumeMods(r, want); err != nil {
			return err
		}
		prior = &r
	}
	// 要約を宣言していない MOD は、中身の変化を確かめられないことを実行前に知らせる
	for _, l := range digestNotices(p, modsForRun(p, bind.Mod, judgeMod, anyJudge)) {
		fmt.Fprintln(stdout, l)
	}
	ctx, cancel := context.WithTimeout(context.Background(), opts.Timeout)
	defer cancel()
	totalPassed, totalCount := 0, 0
	for _, s := range suites {
		// 制限時間は全定義で共有する。過ぎていれば、残りの定義は解かせずに止まる（不合格として記録しない）。
		if err := ctx.Err(); err != nil {
			return fmt.Errorf("制限時間を過ぎたため、定義 %s 以降を実行しませんでした: %w", s.ID, err)
		}
		r := bench.RunOpts(ctx, hostInvoker{h}, s, opts.Capability, bench.RunOptions{
			Judge: judgeCapabilityFor(s, opts.JudgeCapability), Prior: prior, Parallel: opts.Parallel})
		r.Artifact, r.ArtifactDigest = artifactID, artifactDigest
		// 結果に、答えを出したMODと判定に使ったMODを記録する（後で結果どうしを比べる時の確認に使う）
		recordMods(&r, p, bind.Mod, judgeMod, hasJudgeCase(s))
		// 期限切れで途中で止まった結果は、完全な結果としては保存せず、途中結果（partial）として残す。残りの定義も解かせない。
		if len(r.Cases) < r.Total {
			partialPath, err := bench.WritePartial(filepath.Join(p.Dir, "results", "benchmarks", "partial"), r)
			if err != nil {
				return err
			}
			rel, _ := filepath.Rel(p.Dir, partialPath)
			return fmt.Errorf("制限時間を過ぎたため、定義 %s は %d / %d 問で止まりました。途中結果: %s（続きは oll bench --resume %s --suite <定義ファイル> <projectフォルダ> で解けます）: %w", s.ID, len(r.Cases), r.Total, filepath.ToSlash(rel), filepath.ToSlash(rel), ctx.Err())
		}
		prior = nil
		path, err := bench.WriteReport(filepath.Join(p.Dir, "results", "benchmarks"), r)
		if err != nil {
			return err
		}
		if len(suites) > 1 {
			fmt.Fprintf(stdout, "%s: 合格 %d / %d\n", s.ID, r.Passed, r.Total)
		} else {
			fmt.Fprintf(stdout, "合格 %d / %d\n", r.Passed, r.Total)
		}
		if ms := r.AverageDurationMS(); ms > 0 {
			fmt.Fprintf(stdout, "  平均応答 %d ms\n", ms)
		}
		if chars := r.AverageOutputChars(); chars > 0 {
			fmt.Fprintf(stdout, "  平均の答えの長さ %d 文字\n", chars)
		}
		for _, c := range r.Cases {
			if !c.Passed {
				fmt.Fprintf(stdout, "  不合格: %s（%s）\n", c.ID, c.Reason)
			}
		}
		if err := saveBenchRecord(p, r, path); err != nil {
			return err
		}
		fmt.Fprintf(stdout, "結果: %s\n", path)
		totalPassed += r.Passed
		totalCount += r.Total
	}
	if len(suites) > 1 {
		fmt.Fprintf(stdout, "全体: 合格 %d / %d（定義 %d 件）\n", totalPassed, totalCount, len(suites))
	}
	return nil
}

// {"責務":{"saveBenchRecord":"ベンチマークの実行を、実行記録（kind: bench）として runs/ に残す"},
//
//	"処理":["問題ごとの状態・理由・イベントを記録に写す","合計と結果ファイルの場所を出力に入れる","runs/ へ書く"],
//	"引数":{"p":"Project","r":"ベンチマークの結果","path":"結果ファイルの場所"},
//	"エラー":{"error":"記録を残せない"},
//	"補足":"問題が不合格でも、実行そのものは成功として記録する（合否は出力の passed で見る）"}
func saveBenchRecord(p *project.Project, r bench.Report, path string) error {
	rec := project.RunRecord{Kind: project.KindBench, Entry: r.Suite, Status: flow.StatusSucceeded,
		StartedAt: r.StartedAt, FinishedAt: r.FinishedAt,
		Nodes: map[string]string{}, NodeErrors: map[string]string{},
		NodeEvents: map[string][]event.Event{}, EventsDropped: map[string]int{},
		Output: map[string]any{"capability": r.Capability, "total": r.Total, "passed": r.Passed, "report": path}}
	for _, c := range r.Cases {
		if c.Passed {
			rec.Nodes[c.ID] = flow.StatusSucceeded
		} else {
			rec.Nodes[c.ID] = flow.StatusFailed
			rec.NodeErrors[c.ID] = strings.TrimSpace(c.Reason + " " + c.Error)
		}
		if len(c.Events) > 0 {
			rec.NodeEvents[c.ID] = c.Events
		}
		if c.EventsDropped > 0 {
			rec.EventsDropped[c.ID] = c.EventsDropped
		}
	}
	_, err := project.SaveRun(p, rec)
	return err
}
