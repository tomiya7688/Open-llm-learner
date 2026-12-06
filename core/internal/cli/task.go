package cli

import (
	"context"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// defaultTaskTimeout は、タスク全体の既定の制限時間。
const defaultTaskTimeout = 30 * time.Minute

// {"責務":{"TaskOptions":"oll task run の指定を表す"},
//
//	"フィールド":{"ProjectDir":"Projectのフォルダ","TaskID":"タスクの識別子","Input":"タスクの最初の入力（nilなら未指定）",
//	  "Resume":"保存から続きを実行するか","UserMods":"利用者のMOD置き場（空可）","OfficialMods":"公式MODの場所（空可）",
//	  "Timeout":"タスク全体の制限時間","Parallel":"同時に実行する段階の数（1以上。0なら1）"}}
type TaskOptions struct {
	ProjectDir   string
	TaskID       string
	Input        map[string]any
	Resume       bool
	UserMods     string
	OfficialMods string
	Timeout      time.Duration
	Parallel     int
}

// {"責務":{"ParseTaskRunArgs":"oll task run の引数を読み、指定にする"},
//
//	"処理":["フラグを読む（--input・--resume・--user-mods・--official-mods・--timeout・--parallel）","位置引数は Projectのフォルダとタスクの識別子",
//	  "--resume と --input の同時指定は拒否する","--parallel は1以上にする"],
//	"引数":{"args":"run の後ろの引数","stderr":"使い方の表示先"},"戻り値":{"opts":"指定","err":"引数の誤り"}}
func ParseTaskRunArgs(args []string, stderr io.Writer) (TaskOptions, error) {
	fs := flag.NewFlagSet("task run", flag.ContinueOnError)
	fs.SetOutput(stderr)
	input := fs.String("input", "", "タスクの最初の入力（JSONのオブジェクト）")
	resume := fs.Bool("resume", false, "保存から続きを実行する")
	userMods := fs.String("user-mods", "", "利用者のMOD置き場")
	officialMods := fs.String("official-mods", "", "公式MODの場所")
	timeout := fs.Duration("timeout", defaultTaskTimeout, "タスク全体の制限時間")
	parallel := fs.Int("parallel", 1, "同時に実行する段階の数（1以上）")
	if err := fs.Parse(args); err != nil {
		return TaskOptions{}, err
	}
	if fs.NArg() != 2 {
		return TaskOptions{}, fmt.Errorf("Projectのフォルダとタスクの識別子を指定してください（例: oll task run ./myproject summarize）")
	}
	if *parallel < 1 {
		return TaskOptions{}, fmt.Errorf("--parallel は1以上にしてください")
	}
	opts := TaskOptions{ProjectDir: fs.Arg(0), TaskID: fs.Arg(1), Resume: *resume,
		UserMods: *userMods, OfficialMods: *officialMods, Timeout: *timeout, Parallel: *parallel}
	if *input != "" {
		if err := json.Unmarshal([]byte(*input), &opts.Input); err != nil || opts.Input == nil {
			return TaskOptions{}, fmt.Errorf("--input はJSONのオブジェクトにしてください")
		}
	}
	if opts.Resume && opts.Input != nil {
		return TaskOptions{}, fmt.Errorf("--resume と --input は同時に使えません（続きは保存の入力で行います）")
	}
	return opts, nil
}

// {"責務":{"RunTask":"タスクの段階を、実行できる段階から並列に（上限まで）実行し、段階ごとに保存する（失敗で止まり、再開できる）"},
//
//	"処理":["Projectを開きMODを準備する","タスクを読み、保存の有無と --resume の組合せを確かめる",
//	  "実行できる段階（use の段階が全て成功、use が無ければ前の段階が全て成功）を集め、上限まで同時に実行する",
//	  "段階が終わるたびに保存を書く","失敗したら、それ以上の段階を始めず止まる","全て成功したら最後の段階の出力を表示する"],
//	"引数":{"opts":"指定","stdout":"結果の出力先"},
//	"エラー":{"error":"タスクの誤り・保存の組合せの誤り・段階の失敗（段階の名前を含む）"}}
func RunTask(opts TaskOptions, stdout io.Writer) error {
	if opts.Resume && opts.Input != nil {
		return fmt.Errorf("--resume と --input は同時に使えません（続きは保存の入力で行います）")
	}
	p, h, err := openHost(opts.ProjectDir, opts.UserMods, opts.OfficialMods)
	if err != nil {
		return err
	}
	defer h.Shutdown()
	task, err := p.LoadTask(opts.TaskID)
	if err != nil {
		return err
	}
	save, exists, err := p.LoadSave(opts.TaskID)
	if err != nil {
		return err
	}
	input := opts.Input
	switch {
	case exists && !opts.Resume:
		return fmt.Errorf("タスク %q には保存があります。続きから実行するには --resume を付けてください", opts.TaskID)
	case !exists && opts.Resume:
		return fmt.Errorf("タスク %q の続きから実行する保存がありません", opts.TaskID)
	case exists:
		if err := sameStages(save, task); err != nil {
			return err
		}
		input = save.Input
	default:
		if input == nil {
			input = map[string]any{}
		}
		save = project.NewSave(task, input)
		if err := p.WriteSave(save); err != nil {
			return err
		}
	}

	timeout := opts.Timeout
	if timeout <= 0 {
		// 0 以下の指定で即座に期限切れにならないよう、既定の制限時間を使う。
		timeout = defaultTaskTimeout
	}
	ctx, cancel := context.WithTimeout(context.Background(), timeout)
	defer cancel()
	maxPar := opts.Parallel
	if maxPar < 1 {
		maxPar = 1
	}
	for {
		batch := readyStages(save, task)
		if len(batch) == 0 {
			break
		}
		if err := runBatch(ctx, p, h, &save, task, input, batch, maxPar); err != nil {
			return err
		}
	}
	for _, st := range save.Stages {
		if st.Status != project.StageSucceeded {
			// 失敗は上で返しているため、ここに来るのは保存と定義の食い違いだけ。
			return fmt.Errorf("段階 %q が実行されていません", st.ID)
		}
	}
	last := save.Stages[len(save.Stages)-1]
	for _, st := range save.Stages {
		fmt.Fprintf(os.Stderr, "段階 %s（入口 %s）: %s\n", st.ID, st.Entry, st.Status)
	}
	return writeJSON(stdout, last.Output)
}

// {"責務":{"readyStages":"今実行できる段階（まだ成功していず、入力の段階が全て成功したもの）の位置を、宣言の順に返す"},
//
//	"引数":{"save":"保存","t":"タスク定義"},"戻り値":{"idx":"実行できる段階の位置（空なら無い）"}}
func readyStages(save project.Save, t project.Task) []int {
	var out []int
	for i := range save.Stages {
		if save.Stages[i].Status == project.StageSucceeded {
			continue
		}
		if depsDone(save, i, t.Stages[i].Use) {
			out = append(out, i)
		}
	}
	return out
}

// {"責務":{"depsDone":"段階 i の入力になる段階が全て成功したかを確かめる（use が無ければ、前の段階が全て成功したか）"},
//
//	"引数":{"save":"保存","i":"段階の位置","use":"段階の use（空可）"},"戻り値":{"ok":"実行してよいならtrue"}}
func depsDone(save project.Save, i int, use []string) bool {
	if len(use) == 0 {
		for j := 0; j < i; j++ {
			if save.Stages[j].Status != project.StageSucceeded {
				return false
			}
		}
		return true
	}
	for _, u := range use {
		if !stageSucceeded(save, u) {
			return false
		}
	}
	return true
}

// {"責務":{"stageSucceeded":"段階の名前が保存で成功しているかを返す"},
//
//	"引数":{"save":"保存","id":"段階の名前"},"戻り値":{"ok":"成功していればtrue"}}
func stageSucceeded(save project.Save, id string) bool {
	for _, st := range save.Stages {
		if st.ID == id {
			return st.Status == project.StageSucceeded
		}
	}
	return false
}

// {"責務":{"runBatch":"実行できる段階をまとめて（上限まで同時に）実行し、段階が終わるたびに保存を書く"},
//
//	"処理":["各段階の入力を、開始前の保存から作る（同じ束の段階どうしは入力にならない）",
//	  "段階ごとに goroutine で実行し、同時数を上限で絞る","終わった段階は保存へ入れて書く（書き込みは1つずつ）",
//	  "束の中で最初の失敗を返す（成功した段階は保存に残る）"],
//	"引数":{"ctx":"タスク全体の文脈","p":"Project","h":"Coreのhost","save":"保存（段階を書き換える）",
//	  "t":"タスク定義","input":"タスクの最初の入力","batch":"実行する段階の位置","maxPar":"同時に実行する上限（1以上）"},
//	"エラー":{"error":"束の中の最初の段階の失敗、または保存を書けない"},"副作用":"runs/ に記録を作り、saves/ を書き換える"}
func runBatch(ctx context.Context, p *project.Project, h *host.Host, save *project.Save, t project.Task, input map[string]any, batch []int, maxPar int) error {
	states := make([]project.StageState, len(batch))
	inputs := make([]map[string]any, len(batch))
	for k, i := range batch {
		states[k] = save.Stages[i]
		states[k].StartedAt = time.Now().UTC()
		inputs[k] = map[string]any{"input": input, "stages": succeededOutputs(save, t.Stages[i].Use)}
	}
	errs := make([]error, len(batch))
	var mu sync.Mutex
	sem := make(chan struct{}, maxPar)
	var wg sync.WaitGroup
	for k, i := range batch {
		wg.Add(1)
		go func(k, i int) {
			defer wg.Done()
			sem <- struct{}{}
			defer func() { <-sem }()
			errs[k] = runStage(ctx, p, h, &states[k], save.Task, inputs[k], t.Stages[i])
			// 保存への書き込みは1つずつにする（同時に書くと内容が混ざるため）。
			mu.Lock()
			defer mu.Unlock()
			save.Stages[i] = states[k]
			if werr := p.WriteSave(*save); werr != nil && errs[k] == nil {
				errs[k] = werr
			}
		}(k, i)
	}
	wg.Wait()
	for _, err := range errs {
		if err != nil {
			return err
		}
	}
	return nil
}

// {"責務":{"runStage":"段階1件を、失敗したら再試行の回数まで実行し直して、結果を st に入れる（保存へは書かない）"},
//
//	"処理":["試行ごとに入口を実行して実行記録を残す（task・stage を入れる）","成功したら succeeded と出力を入れて終わる",
//	  "失敗したら、再試行が残っていて制限時間内なら同じ入口を実行し直す","全て失敗したら failed と最後の理由を入れる"],
//	"引数":{"ctx":"タスク全体の文脈","p":"Project","h":"Coreのhost","st":"段階の状態（結果を入れる）","taskID":"タスクの識別子",
//	  "stageInput":"段階の入力","def":"段階の定義（retry を使う）"},
//	"エラー":{"error":"段階の失敗（段階の名前と累計の試行の回数を含む）"},
//	"副作用":"runs/ に試行ごとに記録を作る"}
func runStage(ctx context.Context, p *project.Project, h *host.Host, st *project.StageState, taskID string, stageInput map[string]any, def project.Stage) error {
	var lastErr error
	for attempt := 1; attempt <= 1+def.Retry; attempt++ {
		// 試行回数は再開をまたいで累計する（保存に残っている回数に足す）。
		st.Attempts++
		res, err := attemptStage(ctx, p, h, taskID, st, stageInput)
		if err == nil {
			st.Status = project.StageSucceeded
			st.Output = res.Output
			st.Error = ""
			return nil
		}
		lastErr = err
		// 実行記録を残せなかった試行は再試行しない（同じ入口を再実行すると副作用が重なるため）。
		var rerr *recordError
		if errors.As(err, &rerr) {
			break
		}
		// 制限時間を過ぎていたら、残りの再試行は行わない。
		if ctx.Err() != nil {
			break
		}
	}
	st.Status = project.StageFailed
	st.Error = lastErr.Error()
	return fmt.Errorf("段階 %q が失敗しました（累計 %d 回実行）: %w", st.ID, st.Attempts, lastErr)
}

// {"責務":{"attemptStage":"段階の入口を1回実行し、その試行の実行記録を残す"},
//
//	"処理":["入口を読んで実行する","試行の結果を実行記録（task・stage を入れる）に残し、記録の RunID を段階に入れる",
//	  "記録を残せなかった場合は失敗として返す"],
//	"引数":{"ctx":"タスク全体の文脈","p":"Project","h":"Coreのhost","taskID":"タスクの識別子","st":"この段階の状態",
//	  "stageInput":"段階の入力"},
//	"戻り値":{"res":"Flowの結果（失敗時も入る）","err":"試行の失敗（nil なら成功）"},
//	"副作用":"runs/ に記録を1件作る"}
func attemptStage(ctx context.Context, p *project.Project, h *host.Host, taskID string, st *project.StageState, stageInput map[string]any) (flow.Result, error) {
	started := time.Now().UTC()
	f, err := p.LoadFlow(st.Entry)
	var res flow.Result
	runErr := err
	if err == nil {
		res, runErr = f.RunWith(ctx, hostInvoker{h}, stageInput, 0)
	}
	rec := project.RunRecord{Kind: project.KindFlow, Entry: st.Entry, Task: taskID, Stage: st.ID,
		Status: runStatus(ctx, runErr), StartedAt: started, FinishedAt: time.Now().UTC(),
		Nodes: res.Status, NodeTimes: res.Timing, NodeErrors: res.Errors,
		NodeEvents: res.Events, EventsDropped: res.EventsDropped, Output: res.Output}
	if runErr != nil {
		rec.Error = runErr.Error()
	}
	path, recErr := project.SaveRun(p, rec)
	st.FinishedAt = rec.FinishedAt
	if recErr != nil {
		// 実行記録の保存に失敗した試行も失敗として扱う（保存と記録が食い違わないため）。
		// 記録の番号は残っていないので、段階には入れない。
		if runErr == nil {
			runErr = &recordError{err: fmt.Errorf("実行記録を残せませんでした: %w", recErr)}
		}
		return res, runErr
	}
	st.RunID = strings.TrimSuffix(filepath.Base(path), ".json")
	return res, runErr
}

// {"責務":{"recordError":"実行記録を残せなかったことを表す（この種の失敗は再試行しない）"},
//
//	"フィールド":{"err":"元の失敗"}}
type recordError struct {
	err error
}

// {"責務":{"Error":"失敗の内容を返す"},"戻り値":{"msg":"失敗の内容"}}
func (e *recordError) Error() string {
	return e.err.Error()
}

// {"責務":{"Unwrap":"元の失敗を返す（errors.Is・errors.As で辿れるようにする）"},"戻り値":{"err":"元の失敗"}}
func (e *recordError) Unwrap() error {
	return e.err
}

// {"責務":{"succeededOutputs":"保存のうち成功済みの段階の出力を、段階の名前をキーにして返す（use があれば、その段階だけ）"},
//
//	"処理":["use が空なら、成功済みの全段階を入れる","use があれば、その名前の成功済みの段階だけを入れる"],
//	"引数":{"save":"保存","use":"受け取る段階の名前（空なら全部）"},"戻り値":{"out":"段階の名前 → 出力"}}
func succeededOutputs(save *project.Save, use []string) map[string]any {
	want := map[string]bool{}
	for _, u := range use {
		want[u] = true
	}
	out := map[string]any{}
	for _, st := range save.Stages {
		if st.Status != project.StageSucceeded {
			continue
		}
		if len(use) > 0 && !want[st.ID] {
			continue
		}
		out[st.ID] = st.Output
	}
	return out
}

// {"責務":{"sameStages":"保存の段階が、今のタスク定義と同じ並びかを確かめる（定義が変わった後の再開を防ぐ）"},
//
//	"処理":["段階の数を比べる","段階ごとに id・入口・use を比べる"],
//	"引数":{"save":"保存","t":"タスク定義"},"エラー":{"error":"段階の並びが違う"}}
func sameStages(save project.Save, t project.Task) error {
	if len(save.Stages) != len(t.Stages) {
		return fmt.Errorf("保存の段階がタスクの定義と違います（定義を変えたら、保存を消してから実行してください）")
	}
	for i, st := range t.Stages {
		if save.Stages[i].ID != st.ID || save.Stages[i].Entry != st.Entry || !equalStrings(save.Stages[i].Use, st.Use) {
			return fmt.Errorf("保存の段階 %q がタスクの定義と違います（定義を変えたら、保存を消してから実行してください）", st.ID)
		}
	}
	return nil
}

// {"責務":{"equalStrings":"2つの文字列の並びが同じかを確かめる（順序も含む）"},
//
//	"引数":{"a":"1つ目","b":"2つ目"},"戻り値":{"same":"長さも中身も同じならtrue"}}
func equalStrings(a, b []string) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

// {"責務":{"TaskStatus":"タスクの保存を JSON で表示する（保存が無ければその旨を表示する）"},
//
//	"引数":{"projectDir":"Projectのフォルダ","id":"タスクの識別子","stdout":"出力先"},"エラー":{"error":"Projectを開けない・保存が読めない"}}
func TaskStatus(projectDir, id string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	save, ok, err := p.LoadSave(id)
	if err != nil {
		return err
	}
	if !ok {
		fmt.Fprintln(stdout, "保存はありません")
		return nil
	}
	return writeJSON(stdout, save)
}

// {"責務":{"ResetTask":"タスクの保存を履歴へ移し、次の実行を新しい保存から始められるようにする（前の保存と実行記録は残す）"},
//
//	"処理":["Projectを開き、保存を履歴へ移す","保存が無ければその旨を、移せたら移し先と実行記録が残ることを表示する"],
//	"引数":{"projectDir":"Projectのフォルダ","id":"タスクの識別子","stdout":"結果の出力先"},
//	"エラー":{"error":"Projectを開けない・保存を移せない"},"副作用":"saves/ の保存を saves/history/ へ移す"}
func ResetTask(projectDir, id string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	dst, existed, err := p.ArchiveSave(id)
	if err != nil {
		return err
	}
	if !existed {
		fmt.Fprintln(stdout, "消す保存はありません")
		return nil
	}
	fmt.Fprintf(stdout, "タスク %s の保存を履歴へ移しました（%s。実行記録は runs/ に残ります）\n", id, filepath.Base(dst))
	return nil
}

// {"責務":{"TaskList":"タスクの定義の一覧を表に出す（段階数と、保存の進み具合）"},
//
//	"処理":["tasks/ の識別子を並べる（無ければ「タスクはありません」）",
//	  "定義を読めたら段階数と保存の状態（無し・成功 k/n・失敗あり）を出す。読めなければその誤りを出す"],
//	"引数":{"projectDir":"Projectのフォルダ","stdout":"出力先"},"エラー":{"error":"Projectを開けない・一覧を読めない"}}
func TaskList(projectDir string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	ids, err := p.ListTasks()
	if err != nil {
		return err
	}
	if len(ids) == 0 {
		fmt.Fprintln(stdout, "タスクはありません")
		return nil
	}
	fmt.Fprintf(stdout, "%-24s %-6s %s\n", "識別子", "段階", "保存")
	for _, id := range ids {
		task, err := p.LoadTask(id)
		if err != nil {
			fmt.Fprintf(stdout, "%-24s %-6s %s\n", id, "-", "定義の誤り: "+err.Error())
			continue
		}
		save, ok, err := p.LoadSave(id)
		state := "なし"
		if err != nil {
			state = "読めません: " + err.Error()
		} else if ok {
			state = saveProgress(save)
		}
		fmt.Fprintf(stdout, "%-24s %-6d %s\n", id, len(task.Stages), state)
	}
	return nil
}

// {"責務":{"saveProgress":"保存の進み具合を1行で表す（失敗があれば失敗、無ければ成功の数）"},
//
//	"引数":{"save":"保存"},"戻り値":{"text":"表示用の文字列"}}
func saveProgress(save project.Save) string {
	succeeded, failed := 0, 0
	for _, st := range save.Stages {
		switch st.Status {
		case project.StageSucceeded:
			succeeded++
		case project.StageFailed:
			failed++
		}
	}
	if failed > 0 {
		return fmt.Sprintf("失敗あり（成功 %d/%d）", succeeded, len(save.Stages))
	}
	return fmt.Sprintf("成功 %d/%d", succeeded, len(save.Stages))
}

// {"責務":{"TaskHistory":"タスクの前の保存（履歴）の名前を新しい順に表示する（無ければその旨を表示する）"},
//
//	"引数":{"projectDir":"Projectのフォルダ","id":"タスクの識別子","stdout":"出力先"},
//	"エラー":{"error":"Projectを開けない・識別子の形が違う・フォルダを読めない"}}
func TaskHistory(projectDir, id string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	names, err := p.ListSaveHistory(id)
	if err != nil {
		return err
	}
	if len(names) == 0 {
		fmt.Fprintln(stdout, "履歴はありません")
		return nil
	}
	for _, n := range names {
		fmt.Fprintf(stdout, "saves/history/%s\n", n)
	}
	return nil
}

// {"責務":{"TaskPlan":"タスクを実行した場合の段階の並び（同時に動く段階の組＝波）を、実行せずに表示する"},
//
//	"処理":["タスクを読み、保存があればその状態から、無ければ全段階 pending から始める",
//	  "実行できる段階を波として表示し、その波が全て成功したものとして次の波を求める（実行はしない）",
//	  "残りが無ければ「実行する段階はありません」と表示する"],
//	"引数":{"projectDir":"Projectのフォルダ","id":"タスクの識別子","stdout":"出力先"},
//	"エラー":{"error":"Projectを開けない・定義が読めない・保存が読めない"}}
func TaskPlan(projectDir, id string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	task, err := p.LoadTask(id)
	if err != nil {
		return err
	}
	sim, exists, err := p.LoadSave(id)
	if err != nil {
		return err
	}
	if !exists {
		sim = project.NewSave(task, map[string]any{})
	}
	wave := 0
	for {
		batch := readyStages(sim, task)
		if len(batch) == 0 {
			break
		}
		wave++
		names := make([]string, 0, len(batch))
		for _, i := range batch {
			names = append(names, sim.Stages[i].ID)
			sim.Stages[i].Status = project.StageSucceeded
		}
		fmt.Fprintf(stdout, "波 %d: %s\n", wave, strings.Join(names, ", "))
	}
	if wave == 0 {
		fmt.Fprintln(stdout, "実行する段階はありません（全て成功済み）")
	}
	return nil
}

// {"責務":{"TaskRestore":"タスクの履歴の保存を現在の保存へ戻す（oll task restore）"},
//
//	"処理":["Projectを開く","RestoreSave で履歴の保存を戻す（現在の保存は履歴へ移る）","戻した名前と、移した先を表示する"],
//	"引数":{"projectDir":"Projectのフォルダ","id":"タスクの識別子","name":"履歴のファイル名（oll task history の表示）","stdout":"出力先"},
//	"エラー":{"error":"Projectを開けない・名前がこのタスクの履歴に無い・保存の形式が違う"},
//	"副作用":"saves/ を書き換える（現在の保存が履歴へ移る）"}
func TaskRestore(projectDir, id, name string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	archived, err := p.RestoreSave(id, name)
	if err != nil {
		return err
	}
	if archived == "" {
		fmt.Fprintf(stdout, "タスク %s の保存を %s から戻しました（戻す前の保存は無かった）\n", id, name)
		return nil
	}
	fmt.Fprintf(stdout, "タスク %s の保存を %s から戻しました（戻す前の保存は %s へ移しました）\n", id, name, filepath.Base(archived))
	return nil
}
