package flow

import (
	"context"
	"errors"
	"fmt"
	"sync"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
)

// 1ノードが保存するイベントの上限（件数）。超えた分は件数だけ数える。
const maxNodeEvents = 200

// 準備の済んだノード（入力は組み立て済み）。
type prepared struct {
	n      Node
	inputs map[string]any
}

// ノードの実行結果。反映（commit）は宣言の順に、1つずつ行う。
type outcome struct {
	n       Node
	inputs  map[string]any
	outputs map[string]any
	chosen  string
	status  string
	err     error
	// 実行の開始・終了時刻（反映の時に記録する）
	started  time.Time
	finished time.Time
	// MODのイベントを集めた器（modノードだけ）
	events *event.Collector
}

// {"責務":{"Run":"Flowを実行し、endノードが受け取った値を返す。依存のないノードは同時に実行する"},
//
//	"処理":["エッジとノードの状態を作る","準備のできたノードを一回分集める（入力が無効なものはスキップする）",
//	  "集めたノードを同時に実行する（MODの呼出し・loop・call など）","結果を宣言の順に反映する（状態の set・get と出るエッジ）",
//	  "全ノードが終わるまで繰り返す"],
//	"引数":{"ctx":"期限と取消し","inv":"MODを呼ぶ相手","input":"startノードへ渡す入力"},
//	"戻り値":{"res":"結果（endの入力と各ノードの状態）"},
//	"エラー":{"error":"ノードの失敗・取消し・期限切れ（ノード名を含む）。取り消された時は未実行のノードを cancelled にする"},
//	"補足":"同じ回に集まったノードは互いに依存しないため、順序を変えても結果は同じになる。状態は実行ごとに新しく作る"}
func (f *Flow) Run(ctx context.Context, inv Invoker, input map[string]any) (Result, error) {
	return f.RunWith(ctx, inv, input, 0)
}

// {"責務":{"RunWith":"Flowを実行する。同時に動くノードの数を maxParallel 以下に抑える"},
//
//	"処理":["Run と同じ流れで実行し、同時実行の上限を設定する"],
//	"引数":{"ctx":"期限と取消し","inv":"MODを呼ぶ相手","input":"startへの入力","maxParallel":"同時に実行するノードの上限（0 以下は無制限）"},
//	"戻り値":{"res":"結果","err":"失敗・取消し・期限切れ"},
//	"補足":"上限を1にすると、依存の無いノードも1つずつ実行される（試験や、MODが同時に動けない時に使う）"}
func (f *Flow) RunWith(ctx context.Context, inv Invoker, input map[string]any, maxParallel int) (Result, error) {
	r := newRunner(f, inv)
	if maxParallel > 0 {
		r.limit = maxParallel
	}
	for !r.allDone() {
		batch, progressed, err := r.readyBatch(ctx)
		if err != nil {
			r.cancelRest(ctx)
			return r.result(), err
		}
		if !progressed {
			return r.result(), errors.New("Flowが進められません（依存が解けません）")
		}
		for _, o := range r.executeBatch(ctx, batch, input) {
			if err := r.commit(o); err != nil {
				r.cancelRest(ctx)
				return r.result(), err
			}
		}
	}
	return r.result(), nil
}

// {"責務":{"result":"実行の結果（endの値・状態・時刻・エラー）を組み立てる"},
//
//	"処理":["endの値が無ければ空のマップにする","状態・時刻・エラーを写す"],"戻り値":{"res":"結果"}}
func (r *runner) result() Result {
	out := r.endOut
	if out == nil {
		out = map[string]any{}
	}
	return Result{Output: out, Status: r.status, Timing: r.timing, Errors: r.errs,
		Events: r.events, EventsDropped: r.dropped}
}

// {"責務":{"readyBatch":"今回実行できるノードを宣言の順に集め、入力が無効なものはスキップする"},
//
//	"処理":["文脈が取り消されていたら、そのノードを cancelled にして誤りを返す","入力が無効なノードはスキップし、進んだことにする",
//	  "残りは入力を組み立てて集める"],
//	"引数":{"ctx":"期限と取消し"},
//	"戻り値":{"batch":"今回実行するノード","progressed":"何かが進んだか（スキップを含む）","err":"取消し"}}
func (r *runner) readyBatch(ctx context.Context) ([]prepared, bool, error) {
	var batch []prepared
	progressed := false
	for _, n := range r.f.Nodes {
		if r.status[n.ID] != StatusPending || !r.ready(n.ID) {
			continue
		}
		inputs, active := r.gather(n.ID)
		if len(r.in[n.ID]) > 0 && !active {
			r.skip(n.ID)
			progressed = true
			continue
		}
		if err := ctx.Err(); err != nil {
			r.status[n.ID] = StatusCancelled
			return nil, true, fmt.Errorf("ノード %q は取り消されました: %w", n.ID, err)
		}
		batch = append(batch, prepared{n: n, inputs: inputs})
		progressed = true
	}
	return batch, progressed, nil
}

// {"責務":{"executeBatch":"集めたノードを同時に実行し、結果を宣言の順に返す"},
//
//	"処理":["ノードごとに goroutine で実行する","全てが終わるのを待つ","結果を集めた順（宣言の順）で返す"],
//	"引数":{"ctx":"期限と取消し","batch":"実行するノード","input":"Flowの入力"},
//	"補足":"同時実行数は r.limit で抑える（0 は無制限）",
//	"戻り値":{"outs":"結果（batch と同じ順）"}}
func (r *runner) executeBatch(ctx context.Context, batch []prepared, input map[string]any) []outcome {
	outs := make([]outcome, len(batch))
	var sem chan struct{}
	if r.limit > 0 {
		sem = make(chan struct{}, r.limit)
	}
	var wg sync.WaitGroup
	for i, p := range batch {
		wg.Add(1)
		go func(i int, p prepared) {
			defer wg.Done()
			if sem != nil {
				sem <- struct{}{}
				defer func() { <-sem }()
			}
			started := time.Now()
			o := r.execute(ctx, p.n, p.inputs, input)
			o.started, o.finished = started, time.Now()
			outs[i] = o
		}(i, p)
	}
	wg.Wait()
	return outs
}

// {"責務":{"execute":"ノードを種類ごとに実行する（共有の状態には触れない）"},
//
//	"処理":["制限時間（mod 以外）を区切る","種類ごとに結果を作る（set・get の状態の操作は反映の時に行う）",
//	  "失敗は種類（失敗・制限時間・取消し）を決める"],
//	"引数":{"ctx":"期限と取消し","n":"ノード","inputs":"入力","input":"Flowの入力"},
//	"戻り値":{"o":"結果"}}
func (r *runner) execute(ctx context.Context, n Node, inputs map[string]any, input map[string]any) outcome {
	o := outcome{n: n, inputs: inputs}
	nodeCtx := ctx
	if n.TimeoutMS > 0 && n.Type != TypeMod {
		var cancel context.CancelFunc
		nodeCtx, cancel = context.WithTimeout(ctx, time.Duration(n.TimeoutMS)*time.Millisecond)
		defer cancel()
	}
	switch n.Type {
	case TypeStart:
		o.outputs = input
	case TypeEnd:
		o.outputs = inputs
	case TypeBranch:
		var ok bool
		ok, o.err = decide(n.Op, inputs["value"], n.Compare)
		o.chosen = "false"
		if ok {
			o.chosen = "true"
		}
	case TypeMod:
		col := event.NewCollector(maxNodeEvents)
		o.events = col
		o.outputs, o.status, o.err = r.callWithRetry(event.WithSink(ctx, col.Sink()), n, inputs)
	case TypeLoop:
		o.outputs, o.err = runLoop(nodeCtx, r.inv, n, inputs)
	case TypeCall:
		if n.Body == nil {
			o.err = fmt.Errorf("call ノード %q の flow が読み込まれていません（Projectの外で実行しています）", n.ID)
			break
		}
		var res Result
		res, o.err = n.Body.Run(nodeCtx, r.inv, inputs)
		o.outputs = res.Output
	case TypeAnd:
		o.outputs = map[string]any{"value": truthy(inputs["a"]) && truthy(inputs["b"])}
	case TypeOr:
		o.outputs = map[string]any{"value": truthy(inputs["a"]) || truthy(inputs["b"])}
	case TypeNot:
		o.outputs = map[string]any{"value": !truthy(inputs["a"])}
	case TypeSet:
		v, ok := inputs["value"]
		if !ok {
			o.err = fmt.Errorf("set ノードには value が必要です")
			break
		}
		o.outputs = map[string]any{"value": v}
	case TypeGet:
		// 状態の読取りは反映の時に行う（共有の状態に同時に触れないため）
	}
	if o.err != nil {
		o.status = classify(ctx, nodeCtx, o.err)
	}
	return o
}

// {"責務":{"commit":"ノードの結果を反映する（状態の set・get、endの値、出るエッジ、ノードの状態）"},
//
//	"処理":["set は状態へ保存し、get は状態から読む（無ければ誤り）","失敗は状態に記録し、error の経路があれば流す",
//	  "成功は出るエッジを確定させる"],
//	"引数":{"o":"ノードの結果"},"戻り値":{"err":"経路の無い失敗（ノード名を含む）"}}
func (r *runner) commit(o outcome) error {
	n := o.n
	r.timing[n.ID] = Timing{Started: o.started, Finished: o.finished}
	if o.events != nil {
		evs, dropped := o.events.Snapshot()
		if len(evs) > 0 {
			r.events[n.ID] = evs
		}
		if dropped > 0 {
			r.dropped[n.ID] = dropped
		}
	}
	if o.err == nil && n.Type == TypeSet {
		r.state[n.Key] = o.outputs["value"]
	}
	if o.err == nil && n.Type == TypeGet {
		v, ok := r.state[n.Key]
		if !ok {
			o.err = fmt.Errorf("状態 %q がありません（set より先に実行されているか確かめてください）", n.Key)
			o.status = StatusFailed
		} else {
			o.outputs = map[string]any{"value": v}
		}
	}
	if o.err == nil && n.Type == TypeEnd {
		r.endOut = o.inputs
	}
	if o.err != nil {
		r.status[n.ID] = o.status
		r.errs[n.ID] = o.err.Error()
		// 取消し以外の失敗は、error の出力があればそこへ流して続ける
		if o.status != StatusCancelled && r.hasErrorRoute(n.ID) {
			r.deliverError(n.ID, o.status, o.err)
			return nil
		}
		return fmt.Errorf("ノード %q が失敗しました: %w", n.ID, o.err)
	}
	r.status[n.ID] = StatusSucceeded
	r.deliver(n.ID, o.outputs, o.chosen, o.inputs)
	return nil
}
