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
//	  "nodes":"ノード名 → ノード","endOut":"endノードが受け取った値"}}
type runner struct {
	f      *Flow
	inv    Invoker
	edges  []*edgeRun
	in     map[string][]int
	out    map[string][]int
	status map[string]string
	nodes  map[string]Node
	endOut map[string]any
}

// {"責務":{"Run":"Flowを実行し、endノードが受け取った値を返す"},
//
//	"処理":["エッジとノードの状態を作る","準備のできたノードを、宣言の順に1つずつ実行する（同時実行はしない）",
//	  "ノードの入力が全て確定し、有効なエッジが無ければスキップする","全ノードが終わるまで繰り返す"],
//	"引数":{"ctx":"期限と取消し","inv":"MODを呼ぶ相手","input":"startノードへ渡す入力"},
//	"戻り値":{"res":"結果（endの入力と各ノードの状態）"},
//	"エラー":{"error":"ノードの失敗・取消し・期限切れ（ノード名を含む）"},
//	"補足":"同時実行は仕様で任意のため、この単位では直列に実行する"}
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
		status: map[string]string{}, nodes: map[string]Node{}}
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
	if n.TimeoutMS > 0 {
		var cancel context.CancelFunc
		nodeCtx, cancel = context.WithTimeout(ctx, time.Duration(n.TimeoutMS)*time.Millisecond)
		defer cancel()
	}

	var outputs map[string]any
	var chosen string
	var err error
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
		outputs, err = r.callMod(nodeCtx, n, inputs)
	}
	if err != nil {
		r.status[n.ID] = classify(ctx, nodeCtx, err)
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
//	"処理":["入力をJSONにする","対象を mod+action として呼ぶ","結果をオブジェクトに直す"],
//	"引数":{"ctx":"期限と取消し","n":"ノード","inputs":"入力"},"戻り値":{"outputs":"結果のオブジェクト"},
//	"エラー":{"error":"MODの誤り、または結果がオブジェクトでない"}}
func (r *runner) callMod(ctx context.Context, n Node, inputs map[string]any) (map[string]any, error) {
	payload, err := json.Marshal(inputs)
	if err != nil {
		return nil, err
	}
	raw, err := r.inv.Invoke(ctx, protocol.Target{Mod: n.Mod, Action: n.Action}, payload)
	if err != nil {
		return nil, err
	}
	var out map[string]any
	if err := json.Unmarshal(raw, &out); err != nil {
		return nil, fmt.Errorf("結果がオブジェクトではありません: %w", err)
	}
	return out, nil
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
