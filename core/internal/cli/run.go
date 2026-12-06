// Package cli は、コマンド（oll）の処理を、テストできる関数として提供する。
// 設計: docs/project-format-v1.md・docs/mod-protocol-v1.md
package cli

import (
	"context"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"hostInvoker":"Flowの呼出しを host.Host へ渡す（呼出元はFlow自身なので空）"},
//
//	"フィールド":{"h":"Coreのhost"}}
type hostInvoker struct {
	h *host.Host
}

// {"責務":{"Invoke":"Flowの呼出しを host へ渡す"},
//
//	"引数":{"ctx":"期限と取消し","t":"呼出先","input":"入力"},"戻り値":{"output":"結果"}}
func (hi hostInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	return hi.h.Invoke(ctx, "", t, input)
}

// {"責務":{"RunOptions":"oll run の指定を表す"},
//
//	"フィールド":{"ProjectDir":"Projectのフォルダ","Entry":"入口の名前","Input":"入力（JSONのオブジェクト）",
//	  "UserMods":"利用者のMOD置き場（空可）","OfficialMods":"公式MODの場所（空可）","Timeout":"全体の制限時間"}}
type RunOptions struct {
	ProjectDir   string
	Entry        string
	Input        map[string]any
	UserMods     string
	OfficialMods string
	Timeout      time.Duration
	MaxParallel  int
}

// {"責務":{"ParseRunArgs":"oll run の引数を読み取り、指定にする"},
//
//	"処理":["フラグを読む（--entry・--input・--user-mods・--official-mods・--timeout）","位置引数はProjectのフォルダ1つ","入力のJSONを確かめる"],
//	"引数":{"args":"コマンドライン引数（run の後ろ）","stderr":"使い方の表示先"},
//	"戻り値":{"opts":"指定","err":"引数の誤り"}}
func ParseRunArgs(args []string, stderr io.Writer) (RunOptions, error) {
	fs := flag.NewFlagSet("run", flag.ContinueOnError)
	fs.SetOutput(stderr)
	entry := fs.String("entry", "default", "入口の名前（project.json の entrypoints）")
	input := fs.String("input", "{}", "入力（JSONのオブジェクト）")
	userMods := fs.String("user-mods", "", "利用者のMOD置き場")
	officialMods := fs.String("official-mods", "", "公式MODの場所")
	timeout := fs.Duration("timeout", 10*time.Minute, "全体の制限時間")
	maxParallel := fs.Int("max-parallel", 0, "同時に実行するノードの上限（0 は無制限）")
	if err := fs.Parse(args); err != nil {
		return RunOptions{}, err
	}
	if fs.NArg() != 1 {
		return RunOptions{}, fmt.Errorf("Projectのフォルダを1つ指定してください（例: oll run [--entry default] ./myproject）")
	}
	var in map[string]any
	if err := json.Unmarshal([]byte(*input), &in); err != nil {
		return RunOptions{}, fmt.Errorf("--input はJSONのオブジェクトにしてください: %w", err)
	}
	if *maxParallel < 0 {
		return RunOptions{}, fmt.Errorf("--max-parallel は 0 以上にしてください")
	}
	return RunOptions{ProjectDir: fs.Arg(0), Entry: *entry, Input: in,
		UserMods: *userMods, OfficialMods: *officialMods, Timeout: *timeout, MaxParallel: *maxParallel}, nil
}

// {"責務":{"RunProject":"Projectを開き、MODを探して登録し、権限と能力を整えてFlowを実行する"},
//
//	"処理":["Projectを開く","MODを探して登録する（project → 利用者 → 公式の順）","能力を束縛し、project.json の権限を付与する",
//	  "入口のFlowを読んで実行する","結果を出力する（JSON）"],
//	"引数":{"opts":"指定","stdout":"結果の出力先"},
//	"戻り値":{"err":"失敗の内容（MODの誤りのcodeを含む）"}}
func RunProject(opts RunOptions, stdout io.Writer) error {
	p, h, err := openHost(opts.ProjectDir, opts.UserMods, opts.OfficialMods)
	if err != nil {
		return err
	}
	defer h.Shutdown()
	f, err := p.LoadFlow(opts.Entry)
	if err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(context.Background(), opts.Timeout)
	defer cancel()
	started := time.Now().UTC()
	res, runErr := f.RunWith(ctx, hostInvoker{h}, opts.Input, opts.MaxParallel)
	rec := project.RunRecord{Kind: project.KindFlow, Entry: opts.Entry, Status: runStatus(ctx, runErr), StartedAt: started,
		FinishedAt: time.Now().UTC(), Nodes: res.Status, NodeTimes: res.Timing, NodeErrors: res.Errors,
		NodeEvents: res.Events, EventsDropped: res.EventsDropped, Output: res.Output}
	if runErr != nil {
		rec.Error = runErr.Error()
	}
	path, saveErr := project.SaveRun(p, rec)
	if runErr != nil {
		return runErr
	}
	if saveErr != nil {
		return fmt.Errorf("Flowは成功しましたが、実行記録を残せませんでした: %w", saveErr)
	}
	fmt.Fprintf(os.Stderr, "実行記録: %s\n", path)
	return writeOutput(stdout, res)
}

// {"責務":{"runStatus":"Flowの終了の仕方から、実行記録の状態（succeeded・failed・timed_out・cancelled）を決める"},
//
//	"処理":["誤りが無ければ succeeded","期限切れなら timed_out、取消しなら cancelled","それ以外は failed"],
//	"引数":{"ctx":"実行に使った文脈","err":"Flowの実行の誤り（無ければ nil）"},"戻り値":{"status":"状態の語"}}
func runStatus(ctx context.Context, err error) string {
	switch {
	case err == nil:
		return flow.StatusSucceeded
	case errors.Is(ctx.Err(), context.DeadlineExceeded):
		return flow.StatusTimedOut
	case errors.Is(ctx.Err(), context.Canceled):
		return flow.StatusCancelled
	default:
		return flow.StatusFailed
	}
}

// {"責務":{"writeOutput":"Flowの結果（endの値）を、JSONで出力する"},
//
//	"引数":{"w":"出力先","res":"Flowの結果"},"エラー":{"error":"JSONにできない、または書けない"}}
func writeOutput(w io.Writer, res flow.Result) error {
	return writeJSON(w, res.Output)
}

// {"責務":{"RunFilter":"実行記録の一覧を絞る条件を表す（空・0の項目は絞らない）"},
//
//	"フィールド":{"Task":"タスクの識別子で絞る","Stage":"段階の名前で絞る","Limit":"新しい順に表示する件数（0 は全部）"}}
type RunFilter struct {
	Task  string
	Stage string
	Limit int
}

// {"責務":{"ListRuns":"Projectの実行記録を一覧（識別子・状態・入口・開始・終了）として出す。識別子を指定すると、その記録をJSONで出す"},
//
//	"処理":["絞り込み無しで ListRunsFiltered を呼ぶ"],
//	"引数":{"projectDir":"Projectのフォルダ","id":"実行の識別子（空可）","stdout":"出力先"},
//	"エラー":{"error":"Projectを開けない、記録が読めない、識別子の記録が無い"}}
func ListRuns(projectDir, id string, stdout io.Writer) error {
	return ListRunsFiltered(projectDir, id, RunFilter{}, stdout)
}

// {"責務":{"ListRunsFiltered":"絞り込み条件に合う実行記録を一覧する。識別子を指定した時は、絞り込みを使わず1件をJSONで出す"},
//
//	"処理":["識別子があれば、その1件をJSONで出す（絞り込みは使わない）",
//	  "識別子が無ければ runs/ の一覧を、task・stage が一致するものだけ表に出す（無ければ「記録はありません」）"],
//	"引数":{"projectDir":"Projectのフォルダ","id":"実行の識別子（空可）","f":"絞り込み条件","stdout":"出力先"},
//	"エラー":{"error":"Projectを開けない、記録が読めない、識別子の記録が無い"}}
func ListRunsFiltered(projectDir, id string, f RunFilter, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	if id != "" {
		rec, err := project.LoadRun(p, id)
		if err != nil {
			return err
		}
		return writeJSON(stdout, rec)
	}
	recs, err := project.ListRuns(p)
	if err != nil {
		return err
	}
	var shown []project.RunRecord
	for _, r := range recs {
		if f.Task != "" && r.Task != f.Task {
			continue
		}
		if f.Stage != "" && r.Stage != f.Stage {
			continue
		}
		shown = append(shown, r)
	}
	if f.Limit > 0 && len(shown) > f.Limit {
		// 一覧は古い順なので、末尾（新しい方）から件数分を残す。
		shown = shown[len(shown)-f.Limit:]
	}
	if len(shown) == 0 {
		fmt.Fprintln(stdout, "記録はありません")
		return nil
	}
	fmt.Fprintf(stdout, "%-22s %-6s %-10s %-12s %-10s %-10s %s\n", "識別子", "種類", "状態", "入口", "タスク", "段階", "開始（UTC）")
	for _, r := range shown {
		kind := r.Kind
		if kind == "" {
			kind = project.KindFlow
		}
		fmt.Fprintf(stdout, "%-22s %-6s %-10s %-12s %-10s %-10s %s\n", r.ID, kind, r.Status, r.Entry, dashIfEmpty(r.Task), dashIfEmpty(r.Stage), r.StartedAt.Format("2006-01-02 15:04:05"))
	}
	return nil
}

// {"責務":{"dashIfEmpty":"表の空の欄を「-」で示す"},
//
//	"引数":{"s":"表に出す語（空可）"},"戻り値":{"text":"空なら「-」、そうでなければ語そのもの"}}
func dashIfEmpty(s string) string {
	if s == "" {
		return "-"
	}
	return s
}

// {"責務":{"ParseRunsArgs":"oll runs の引数を読み、Projectのフォルダ・識別子・絞り込み条件にする"},
//
//	"処理":["フラグを読む（--task・--stage）","位置引数は Projectのフォルダ（必須）と実行の識別子（任意）"],
//	"引数":{"args":"runs の後ろの引数","stderr":"使い方の表示先"},
//	"戻り値":{"projectDir":"Projectのフォルダ","id":"実行の識別子（空可）","f":"絞り込み条件","err":"引数の誤り"}}
func ParseRunsArgs(args []string, stderr io.Writer) (string, string, RunFilter, error) {
	fs := flag.NewFlagSet("runs", flag.ContinueOnError)
	fs.SetOutput(stderr)
	task := fs.String("task", "", "タスクの識別子で絞る")
	stage := fs.String("stage", "", "段階の名前で絞る")
	limit := fs.Int("limit", 0, "新しい順に表示する件数（0 は全部）")
	if err := fs.Parse(args); err != nil {
		return "", "", RunFilter{}, err
	}
	if *limit < 0 {
		return "", "", RunFilter{}, fmt.Errorf("--limit は0以上にしてください")
	}
	if fs.NArg() < 1 || fs.NArg() > 2 {
		return "", "", RunFilter{}, fmt.Errorf("使い方: oll runs [--task ID] [--stage 名前] [--limit N] <projectフォルダ> [実行の識別子]")
	}
	id := ""
	if fs.NArg() == 2 {
		id = fs.Arg(1)
	}
	return fs.Arg(0), id, RunFilter{Task: *task, Stage: *stage, Limit: *limit}, nil
}

// {"責務":{"writeJSON":"値を整形したJSONとして書く"},"引数":{"w":"出力先","v":"値"},"エラー":{"error":"JSONにできない、書けない"}}
func writeJSON(w io.Writer, v any) error {
	out, err := json.MarshalIndent(v, "", "  ")
	if err != nil {
		return err
	}
	_, err = fmt.Fprintln(w, string(out))
	return err
}
