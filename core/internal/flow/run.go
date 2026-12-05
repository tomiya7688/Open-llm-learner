package flow

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"reflect"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 状態の名前（仕様の実行状態）。
const (
	StatusPending   = "pending"
	StatusSucceeded = "succeeded"
	StatusSkipped   = "skipped"
	StatusFailed    = "failed"
	StatusCancelled = "cancelled"
	StatusTimedOut  = "timed_out"
)

// {"責務":{"Invoker":"MODの動作を呼ぶ相手を表す（host.Host が満たす）"},
//
//	"メソッド":{"Invoke":"呼出先を指定して動作を呼び、結果（不透明なJSON）を返す"}}
type Invoker interface {
	Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error)
}

// {"責務":{"Result":"Flowの実行結果を表す"},
//
//	"フィールド":{"Output":"endノードが受け取った値","Status":"ノード名 → 実行状態"}}
type Result struct {
	Output map[string]any
	Status map[string]string
}

// エッジの状態。pending は未確定、active は値を渡す、dead は値を渡さない（分岐の反対側など）。
type edgeState int

const (
	edgePending edgeState = iota
	edgeActive
	edgeDead
)

// {"責務":{"edgeRun":"実行中のエッジの状態（値と確定の有無）を保持する"},
//
//	"フィールド":{"from":"元のノード","fromPort":"元の項目","to":"先のノード","toPort":"先の項目",
//	  "order":"順序だけのエッジか（値は渡さない）","state":"確定の状態","value":"渡す値"}}
type edgeRun struct {
	from, fromPort, to, toPort string
	order                      bool
	state                      edgeState
	value                      any
}

// {"責務":{"runner":"1回のFlow実行の状態（ノードごとの状態・エッジ）を保持する"},
//
//	"フィールド":{"f":"検査済みのFlow","inv":"MODを呼ぶ相手","edges":"エッジの実行用の状態",
//	  "in":"ノード → 入るエッジの番号","out":"ノード → 出るエッジの番号","status":"ノード → 実行状態",
//	  "nodes":"ノード名 → ノード","endOut":"endノードが受け取った値",
//	  "state":"set・getが使う実行単位の状態（名前 → 値）"}}
type runner struct {
	f      *Flow
	inv    Invoker
	edges  []*edgeRun
	in     map[string][]int
	out    map[string][]int
	status map[string]string
	nodes  map[string]Node
	endOut map[string]any
	state  map[string]any
}

// {"責務":{"Run":"Flowを実行し、endノードが受け取った値を返す"},
//
//	"処理":["エッジとノードの状態を作る","準備のできたノードを、宣言の順に1つずつ実行する（同時実行はしない）",
//	  "ノードの入力が全て確定し、有効なエッジが無ければスキップする","全ノードが終わるまで繰り返す"],
//	"引数":{"ctx":"期限と取消し","inv":"MODを呼ぶ相手","input":"startノードへ渡す入力"},
//	"戻り値":{"res":"結果（endの入力と各ノードの状態）"},
//	"エラー":{"error":"ノードの失敗・取消し・期限切れ（ノード名を含む）"},
//	"補足":"同時実行は仕様で任意のため、この単位では直列に実行する。状態は実行ごとに新しく作り、loopの本体は自分の状態を持つ"}
func (f *Flow) Run(ctx context.Context, inv Invoker, input map[string]any) (Result, error) {
	r := newRunner(f, inv)
	for {
		if r.allDone() {
			break
		}
		progressed := false
		for _, n := range f.Nodes {
			if r.status[n.ID] != StatusPending || !r.ready(n.ID) {
				continue
			}
			progressed = true
			if err := r.step(ctx, n, input); err != nil {
				r.cancelRest(ctx)
				return Result{Status: r.status}, err
			}
		}
		if !progressed {
			return Result{Status: r.status}, errors.New("Flowが進められません（依存が解けません）")
		}
	}
	out := r.endOut
	if out == nil {
		out = map[string]any{}
	}
	return Result{Output: out, Status: r.status}, nil
}

// {"責務":{"newRunner":"Flowの実行用の状態を、エッジとノードの対応から作る"},
//
//	"引数":{"f":"Flow","inv":"MODを呼ぶ相手"},"戻り値":{"r":"実行の状態"}}
func newRunner(f *Flow, inv Invoker) *runner {
	r := &runner{f: f, inv: inv, in: map[string][]int{}, out: map[string][]int{},
		status: map[string]string{}, nodes: map[string]Node{}, state: map[string]any{}}
	for _, n := range f.Nodes {
		r.status[n.ID] = StatusPending
		r.nodes[n.ID] = n
	}
	add := func(e *edgeRun) {
		idx := len(r.edges)
		r.edges = append(r.edges, e)
		r.in[e.to] = append(r.in[e.to], idx)
		r.out[e.from] = append(r.out[e.from], idx)
	}
	for _, e := range f.Edges {
		fromNode, fromPort, _ := ref(e.From)
		toNode, toPort, _ := ref(e.To)
		add(&edgeRun{from: fromNode, fromPort: fromPort, to: toNode, toPort: toPort})
	}
	for _, n := range f.Nodes {
		for _, a := range n.After {
			add(&edgeRun{from: a, to: n.ID, order: true})
		}
	}
	return r
}

// {"責務":{"cancelRest":"全体が取り消された時、まだ実行していないノードをcancelledにする"},
//
//	"処理":["文脈が取り消されていなければ何もしない","pendingのノードをcancelledにする"],
//	"引数":{"ctx":"全体の文脈"},"副作用":"pendingの状態をcancelledに変える"}
func (r *runner) cancelRest(ctx context.Context) {
	if ctx.Err() == nil {
		return
	}
	for id, s := range r.status {
		if s == StatusPending {
			r.status[id] = StatusCancelled
		}
	}
}

// {"責務":{"allDone":"全ノードが終わった（成功・失敗・スキップ・取消し）かを返す"},
//
//	"戻り値":{"ok":"全て終わっていればtrue"}}
func (r *runner) allDone() bool {
	for _, s := range r.status {
		if s == StatusPending {
			return false
		}
	}
	return true
}

// {"責務":{"ready":"ノードの入るエッジが全て確定したかを返す"},
//
//	"引数":{"id":"ノード名"},"戻り値":{"ok":"全て確定していればtrue"}}
func (r *runner) ready(id string) bool {
	for _, idx := range r.in[id] {
		if r.edges[idx].state == edgePending {
			return false
		}
	}
	return true
}

// {"責務":{"step":"準備のできたノードを1つ実行し、出るエッジを確定させる"},
//
//	"処理":["入るエッジに有効なものが無ければスキップする","入力を組み立てる","種類ごとに実行する","結果で出るエッジを確定させる",
//	  "失敗・取消し・期限切れは状態に記録して返す"],
//	"引数":{"ctx":"期限と取消し","n":"ノード","input":"Flowの入力"},"エラー":{"error":"ノードの失敗"}}
func (r *runner) step(ctx context.Context, n Node, input map[string]any) error {
	inputs, active := r.gather(n.ID)
	if len(r.in[n.ID]) > 0 && !active {
		r.skip(n.ID)
		return nil
	}
	if err := ctx.Err(); err != nil {
		r.status[n.ID] = StatusCancelled
		return fmt.Errorf("ノード %q は取り消されました: %w", n.ID, err)
	}

	nodeCtx := ctx
	// mod は試行ごとに制限時間を区切る（callWithRetry）
	if n.TimeoutMS > 0 && n.Type != TypeMod {
		var cancel context.CancelFunc
		nodeCtx, cancel = context.WithTimeout(ctx, time.Duration(n.TimeoutMS)*time.Millisecond)
		defer cancel()
	}

	var outputs map[string]any
	var chosen string
	var err error
	var fail string
	switch n.Type {
	case TypeStart:
		outputs = input
	case TypeEnd:
		outputs = inputs
		r.endOut = inputs
	case TypeBranch:
		var ok bool
		ok, err = decide(n.Op, inputs["value"], n.Compare)
		chosen = "false"
		if ok {
			chosen = "true"
		}
	case TypeMod:
		outputs, fail, err = r.callWithRetry(ctx, n, inputs)
	case TypeLoop:
		outputs, err = runLoop(nodeCtx, r.inv, n, inputs)
	case TypeCall:
		if n.Body == nil {
			err = fmt.Errorf("call ノード %q の flow が読み込まれていません（Projectの外で実行しています）", n.ID)
			break
		}
		var res Result
		res, err = n.Body.Run(nodeCtx, r.inv, inputs)
		outputs = res.Output
	case TypeAnd:
		outputs = map[string]any{"value": truthy(inputs["a"]) && truthy(inputs["b"])}
	case TypeOr:
		outputs = map[string]any{"value": truthy(inputs["a"]) || truthy(inputs["b"])}
	case TypeNot:
		outputs = map[string]any{"value": !truthy(inputs["a"])}
	case TypeSet:
		// 状態へ入力の value を保存し、同じ値を出力する
		v, ok := inputs["value"]
		if !ok {
			err = fmt.Errorf("set ノードには value が必要です")
			break
		}
		r.state[n.Key] = v
		outputs = map[string]any{"value": v}
	case TypeGet:
		// 状態から key の値を読む（無ければ誤り）
		v, ok := r.state[n.Key]
		if !ok {
			err = fmt.Errorf("状態 %q がありません（set より先に実行されているか確かめてください）", n.Key)
			break
		}
		outputs = map[string]any{"value": v}
	}
	if err != nil {
		if fail == "" {
			fail = classify(ctx, nodeCtx, err)
		}
		r.status[n.ID] = fail
		// 取消し以外の失敗は、error の出力があればそこへ流して続ける
		if fail != StatusCancelled && r.hasErrorRoute(n.ID) {
			r.deliverError(n.ID, fail, err)
			return nil
		}
		return fmt.Errorf("ノード %q が失敗しました: %w", n.ID, err)
	}
	r.status[n.ID] = StatusSucceeded
	r.deliver(n.ID, outputs, chosen, inputs)
	return nil
}

// {"責務":{"gather":"ノードの入力を、固定の入力とエッジの値から組み立てる"},
//
//	"処理":["固定の入力を写す","有効なデータのエッジの値で上書きする","有効なエッジが1つでもあるかを返す"],
//	"引数":{"id":"ノード名"},"戻り値":{"inputs":"入力","active":"有効なエッジが1つでもあるか"}}
func (r *runner) gather(id string) (map[string]any, bool) {
	inputs := map[string]any{}
	for k, v := range r.nodes[id].Inputs {
		inputs[k] = v
	}
	active := false
	for _, idx := range r.in[id] {
		e := r.edges[idx]
		if e.state != edgeActive {
			continue
		}
		active = true
		if !e.order {
			inputs[e.toPort] = e.value
		}
	}
	return inputs, active
}

// {"責務":{"skip":"ノードをスキップし、出るエッジを全て無効にする"},"引数":{"id":"ノード名"},
//
//	"副作用":"状態をskippedにし、出るエッジをdeadにする"}
func (r *runner) skip(id string) {
	r.status[id] = StatusSkipped
	for _, idx := range r.out[id] {
		r.edges[idx].state = edgeDead
	}
}

// {"責務":{"deliver":"成功したノードの結果を、出るエッジへ渡して確定させる"},
//
//	"処理":["順序のエッジは有効にする","分岐は選ばれた側だけ有効にし、値は入力のvalueを渡す","それ以外は項目の値を渡す（無ければnull）"],
//	"引数":{"id":"ノード名","outputs":"項目の値","chosen":"分岐の選択（分岐以外は空）","inputs":"ノードの入力"}}
func (r *runner) deliver(id string, outputs map[string]any, chosen string, inputs map[string]any) {
	for _, idx := range r.out[id] {
		e := r.edges[idx]
		switch {
		case e.order:
			e.state = edgeActive
		case r.nodes[id].Type == TypeBranch:
			if e.fromPort == chosen {
				e.state, e.value = edgeActive, inputs["value"]
			} else {
				e.state = edgeDead
			}
		default:
			e.state, e.value = edgeActive, outputs[e.fromPort]
		}
	}
}

// {"責務":{"callMod":"MODノードの動作を呼び、結果をオブジェクトとして返す"},
//
//	"処理":["入力をJSONにする","対象を能力名または mod+action として呼ぶ","結果をオブジェクトに直す"],
//	"引数":{"ctx":"期限と取消し","n":"ノード","inputs":"入力"},"戻り値":{"outputs":"結果のオブジェクト"},
//	"エラー":{"error":"MODの誤り、または結果がオブジェクトでない"}}
func (r *runner) callMod(ctx context.Context, n Node, inputs map[string]any) (map[string]any, error) {
	payload, err := json.Marshal(inputs)
	if err != nil {
		return nil, err
	}
	target := protocol.Target{Mod: n.Mod, Action: n.Action}
	if n.Capability != "" {
		// 能力名で指定されたら、束縛された提供者へ届く（プロジェクトの選択）
		target = protocol.Target{Capability: n.Capability}
	}
	raw, err := r.inv.Invoke(ctx, target, payload)
	if err != nil {
		return nil, err
	}
	var out map[string]any
	if err := json.Unmarshal(raw, &out); err != nil {
		return nil, fmt.Errorf("結果がオブジェクトではありません: %w", err)
	}
	return out, nil
}

// {"責務":{"runLoop":"本体のFlowを、終了条件が満たされるか上限に達するまで繰り返す"},
//
//	"処理":["入力を状態の初期値とする","本体を状態を入力にして実行し、結果を状態へ上書きする","終了条件を状態で確かめ、満たせば終える",
//	  "上限に達しても満たせなければ誤りにする"],
//	"引数":{"ctx":"期限と取消し","inv":"MODを呼ぶ相手","n":"loopノード","inputs":"ノードの入力（状態の初期値）"},
//	"戻り値":{"state":"最後の状態（ノードの出力になる）"},
//	"エラー":{"error":"本体の失敗、取消し、または上限までに終了条件を満たさなかった"}}
func runLoop(ctx context.Context, inv Invoker, n Node, inputs map[string]any) (map[string]any, error) {
	state := copyMap(inputs)
	for i := 0; i < n.MaxIterations; i++ {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		res, err := n.Body.Run(ctx, inv, state)
		if err != nil {
			return nil, fmt.Errorf("繰り返し %d 回目: %w", i+1, err)
		}
		for k, v := range res.Output {
			state[k] = v
		}
		done, err := decide(n.Until.Op, state[n.Until.Key], n.Until.Compare)
		if err != nil {
			return nil, err
		}
		if done {
			return state, nil
		}
	}
	return nil, fmt.Errorf("終了条件 %q を満たさないまま、上限 %d 回に達しました", n.Until.Key, n.MaxIterations)
}

// {"責務":{"copyMap":"オブジェクトを浅くコピーする（元の入力を書き換えないため）"},
//
//	"引数":{"m":"元のオブジェクト"},"戻り値":{"c":"コピー"}}
func copyMap(m map[string]any) map[string]any {
	c := make(map[string]any, len(m))
	for k, v := range m {
		c[k] = v
	}
	return c
}

// {"責務":{"classify":"失敗の種類を状態の名前に直す（取消し・期限切れを区別する）"},
//
//	"処理":["ノードの期限切れなら timed_out","全体の取消しなら cancelled","それ以外は failed"],
//	"引数":{"ctx":"全体の文脈","nodeCtx":"ノードの文脈","err":"失敗の内容"},"戻り値":{"status":"状態の名前"}}
func classify(ctx, nodeCtx context.Context, err error) string {
	if ctx.Err() != nil {
		return StatusCancelled
	}
	if errors.Is(nodeCtx.Err(), context.DeadlineExceeded) || errors.Is(err, context.DeadlineExceeded) {
		return StatusTimedOut
	}
	return StatusFailed
}

// {"責務":{"decide":"分岐の比較演算子で、値が条件に合うかを返す"},
//
//	"処理":["存在・空・真偽の判定をする","等しい・違うは値を比べる","大小は数値だけを比べる（数値でなければ誤り）"],
//	"引数":{"op":"演算子","v":"比べる値","cmp":"比べる相手（固定値）"},
//	"戻り値":{"ok":"条件に合うか"},"エラー":{"error":"数値でないのに大小を比べた"}}
func decide(op string, v, cmp any) (bool, error) {
	switch op {
	case "exists":
		return v != nil, nil
	case "empty":
		return isEmpty(v), nil
	case "truthy":
		return truthy(v), nil
	case "==":
		return reflect.DeepEqual(v, cmp), nil
	case "!=":
		return !reflect.DeepEqual(v, cmp), nil
	}
	a, ok1 := v.(float64)
	b, ok2 := cmp.(float64)
	if !ok1 || !ok2 || math.IsNaN(a) || math.IsNaN(b) {
		return false, fmt.Errorf("演算子 %s は数値どうしでだけ使えます", op)
	}
	switch op {
	case ">":
		return a > b, nil
	case ">=":
		return a >= b, nil
	case "<":
		return a < b, nil
	case "<=":
		return a <= b, nil
	}
	return false, fmt.Errorf("未知の演算子 %q", op)
}

// {"責務":{"isEmpty":"値が空（null・空文字・空の配列やオブジェクト）かを返す"},"引数":{"v":"値"},"戻り値":{"ok":"空ならtrue"}}
func isEmpty(v any) bool {
	switch x := v.(type) {
	case nil:
		return true
	case string:
		return x == ""
	case []any:
		return len(x) == 0
	case map[string]any:
		return len(x) == 0
	}
	return false
}

// {"責務":{"truthy":"値が真とみなせるかを返す（null・false・0・空は偽）"},"引数":{"v":"値"},"戻り値":{"ok":"真ならtrue"}}
func truthy(v any) bool {
	switch x := v.(type) {
	case nil:
		return false
	case bool:
		return x
	case float64:
		return x != 0
	}
	return !isEmpty(v)
}

// {"責務":{"callWithRetry":"mod の呼出しを、retry の回数まで再試行する（取消しは再試行しない）"},
//
//	"処理":["試行ごとに制限時間（timeout_ms）を新しく区切る","失敗したら、取消しでなく残りの回数があれば待ってから再試行する",
//	  "全部失敗したら最後の状態と誤りを返す（2回以上試した時は回数も書く）"],
//	"引数":{"ctx":"全体の期限と取消し","n":"modノード","inputs":"入力"},
//	"戻り値":{"outputs":"成功時の出力","status":"最終的な状態（成功・失敗・制限時間・取消し）","err":"失敗時の誤り"}}
func (r *runner) callWithRetry(ctx context.Context, n Node, inputs map[string]any) (map[string]any, string, error) {
	attempts := 1
	var delay time.Duration
	if n.Retry != nil {
		attempts += n.Retry.Max
		delay = time.Duration(n.Retry.DelayMS) * time.Millisecond
	}
	var lastErr error
	status := StatusFailed
	for i := 0; i < attempts; i++ {
		if i > 0 {
			if err := sleepCtx(ctx, delay); err != nil {
				return nil, StatusCancelled, fmt.Errorf("ノード %q は再試行の待ち中に取り消されました: %w", n.ID, err)
			}
		}
		attemptCtx, cancel := ctx, context.CancelFunc(func() {})
		if n.TimeoutMS > 0 {
			attemptCtx, cancel = context.WithTimeout(ctx, time.Duration(n.TimeoutMS)*time.Millisecond)
		}
		out, err := r.callMod(attemptCtx, n, inputs)
		if err == nil {
			cancel()
			return out, StatusSucceeded, nil
		}
		status = classify(ctx, attemptCtx, err)
		cancel()
		lastErr = err
		if status == StatusCancelled {
			return nil, status, err
		}
	}
	if attempts > 1 {
		lastErr = fmt.Errorf("%d 回試行しましたが失敗しました: %w", attempts, lastErr)
	}
	return nil, status, lastErr
}

// {"責務":{"sleepCtx":"指定の時間だけ待つ。待ちの途中で文脈が終わったら、待ちを止めて文脈の誤りを返す"},
//
//	"処理":["時間が0以下なら、文脈の状態だけを返す","タイマーと文脈の終わりを待つ"],
//	"引数":{"ctx":"期限と取消し","d":"待つ時間"},"戻り値":{"err":"待ち切ったらnil、文脈が終わったらその誤り"}}
func sleepCtx(ctx context.Context, d time.Duration) error {
	if d <= 0 {
		return ctx.Err()
	}
	t := time.NewTimer(d)
	defer t.Stop()
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-t.C:
		return nil
	}
}

// {"責務":{"hasErrorRoute":"ノードの error の出力に、流し先のエッジがあるかを返す"},
//
//	"引数":{"id":"ノード名"},"戻り値":{"ok":"error の出力から出るデータのエッジが1つでもあるか"}}
func (r *runner) hasErrorRoute(id string) bool {
	for _, idx := range r.out[id] {
		e := r.edges[idx]
		if !e.order && e.fromPort == PortError {
			return true
		}
	}
	return false
}

// {"責務":{"deliverError":"失敗したノードの error の出力へ、失敗の内容を流す（他の出力は無効にする）"},
//
//	"処理":["順序のエッジは有効にする","error の出力のエッジには {code, message} を渡して有効にする","それ以外の出力は無効にする"],
//	"引数":{"id":"失敗したノード名","status":"失敗の種類","err":"失敗の内容"},
//	"副作用":"出るエッジの状態を確定させる"}
func (r *runner) deliverError(id, status string, err error) {
	for _, idx := range r.out[id] {
		e := r.edges[idx]
		switch {
		case e.order:
			e.state = edgeActive
		case e.fromPort == PortError:
			e.state, e.value = edgeActive, map[string]any{"code": status, "message": err.Error()}
		default:
			e.state = edgeDead
		}
	}
}
