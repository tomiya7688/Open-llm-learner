package flow

import (
	"context"
	"encoding/json"
	"errors"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 試験用の偽のMOD呼出。動作名ごとに応答を決める。
type fakeInvoker struct {
	block bool // true なら、文脈が終わるまで待つ（期限切れ・取消しの試験）
}

// {"責務":{"Invoke":"試験用の動作を、固定の応答で返す"},
//
//	"処理":["blockなら文脈が終わるまで待つ","read_textはパスから文字列を作る","echoは入力をそのまま返す","それ以外は誤り"]}
func (f fakeInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	if f.block {
		<-ctx.Done()
		return nil, ctx.Err()
	}
	switch t.Action {
	case "read_text":
		var in struct {
			Path string `json:"path"`
		}
		_ = json.Unmarshal(input, &in)
		return json.RawMessage(`{"text":"読んだ:` + in.Path + `"}`), nil
	case "echo":
		return input, nil
	}
	return nil, errors.New("未知の動作")
}

// {"責務":{"mustParse":"Flowの文字列を読み、失敗したら試験を止める"},"引数":{"t":"試験の枠","s":"Flow(JSON)"},
//
//	"戻り値":{"f":"Flow"}}
func mustParse(t *testing.T, s string) Flow {
	t.Helper()
	f, err := Parse([]byte(s))
	if err != nil {
		t.Fatalf("Flowとして読めるべきです: %v", err)
	}
	return f
}

// {"責務":{"TestLinearFlow":"開始→読み取り→終了の直線Flowが、入力と結果をつないで動くことを確かめる"},
//
//	"処理":["直線のFlowを読む","入力のpathを渡して実行する","endの入力が読み取りの結果になることを見る"]}
func TestLinearFlow(t *testing.T) {
	f := mustParse(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"read","type":"mod","mod":"official.file","action":"read_text"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.path","to":"read.path"},{"from":"read.text","to":"end.text"}]}`)
	res, err := f.Run(context.Background(), fakeInvoker{}, map[string]any{"path": "a.md"})
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["text"] != "読んだ:a.md" {
		t.Fatalf("結果が違います: %v", res.Output)
	}
	if res.Status["read"] != StatusSucceeded {
		t.Fatalf("readの状態が違います: %v", res.Status)
	}
}

// {"責務":{"TestBranchChoosesOnePath":"分岐は選ばれた側だけを実行し、反対側はスキップされることを確かめる"},
//
//	"処理":["数値を比べる分岐を作る","大きい場合と小さい場合で結果を確かめる","選ばれなかった側がスキップされることを見る"]}
func TestBranchChoosesOnePath(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"gate","type":"branch","op":">","compare":5},
		         {"id":"big","type":"mod","mod":"m","action":"echo"},
		         {"id":"small","type":"mod","mod":"m","action":"echo"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.n","to":"gate.value"},
		         {"from":"gate.true","to":"big.x"},{"from":"gate.false","to":"small.x"},
		         {"from":"big.x","to":"end.big"},{"from":"small.x","to":"end.small"}]}`
	f := mustParse(t, src)

	res, err := f.Run(context.Background(), fakeInvoker{}, map[string]any{"n": 9.0})
	if err != nil {
		t.Fatal(err)
	}
	if res.Status["big"] != StatusSucceeded || res.Status["small"] != StatusSkipped {
		t.Fatalf("大きい場合の状態が違います: %v", res.Status)
	}
	if _, ok := res.Output["big"]; !ok {
		t.Fatalf("選ばれた側の結果がありません: %v", res.Output)
	}

	res, err = f.Run(context.Background(), fakeInvoker{}, map[string]any{"n": 1.0})
	if err != nil {
		t.Fatal(err)
	}
	if res.Status["small"] != StatusSucceeded || res.Status["big"] != StatusSkipped {
		t.Fatalf("小さい場合の状態が違います: %v", res.Status)
	}
}

// {"責務":{"TestValidateRejectsBadFlows":"循環・endの欠落・重複入力・分岐の誤った端子を拒否することを確かめる"},
//
//	"処理":["それぞれの誤りを含むFlowを読む","すべて誤りになることを見る"]}
func TestValidateRejectsBadFlows(t *testing.T) {
	head := `"format":"open-llm-learner.flow","format_version":"1",`
	cases := map[string]string{
		"循環": `{` + head + `"nodes":[{"id":"start","type":"start"},{"id":"a","type":"mod","mod":"m","action":"x"},
			{"id":"b","type":"mod","mod":"m","action":"x"},{"id":"end","type":"end"}],
			"edges":[{"from":"a.o","to":"b.i"},{"from":"b.o","to":"a.i"},{"from":"a.o","to":"end.x"}]}`,
		"endなし": `{` + head + `"nodes":[{"id":"start","type":"start"}],"edges":[]}`,
		"重複入力": `{` + head + `"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
			"edges":[{"from":"start.a","to":"end.x"},{"from":"start.b","to":"end.x"}]}`,
		"分岐の端子": `{` + head + `"nodes":[{"id":"start","type":"start"},{"id":"g","type":"branch","op":"truthy"},
			{"id":"end","type":"end"}],"edges":[{"from":"start.a","to":"g.value"},{"from":"g.yes","to":"end.x"}]}`,
		"未知の演算子": `{` + head + `"nodes":[{"id":"start","type":"start"},{"id":"g","type":"branch","op":"~"},
			{"id":"end","type":"end"}],"edges":[]}`,
	}
	for name, src := range cases {
		t.Run(name, func(t *testing.T) {
			if _, err := Parse([]byte(src)); err == nil {
				t.Fatal("誤りのあるFlowが通りました")
			}
		})
	}
}

// {"責務":{"TestNodeTimeoutIsReported":"ノードの制限時間を過ぎると、timed_outとして報告されることを確かめる"},
//
//	"処理":["制限時間の短いノードを作り、応答しない動作を呼ぶ","timed_outの状態と、ノード名入りの誤りを見る"]}
func TestNodeTimeoutIsReported(t *testing.T) {
	f := mustParse(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"slow","type":"mod","mod":"m","action":"x","timeout_ms":50},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.a","to":"slow.a"},{"from":"slow.o","to":"end.o"}]}`)
	res, err := f.Run(context.Background(), fakeInvoker{block: true}, map[string]any{"a": 1.0})
	if err == nil || !strings.Contains(err.Error(), "slow") {
		t.Fatalf("ノード名入りの誤りを期待しました: %v", err)
	}
	if res.Status["slow"] != StatusTimedOut {
		t.Fatalf("timed_out を期待しました: %v", res.Status)
	}
}

// {"責務":{"TestCancelStopsFlow":"文脈が取り消されると、Flowが止まりcancelledになることを確かめる"},
//
//	"処理":["取り消し済みの文脈で実行する","cancelledの状態を見る"]}
func TestCancelStopsFlow(t *testing.T) {
	f := mustParse(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"read","type":"mod","mod":"m","action":"read_text"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.path","to":"read.path"},{"from":"read.text","to":"end.text"}]}`)
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	res, err := f.Run(ctx, fakeInvoker{}, map[string]any{"path": "a"})
	if !errors.Is(err, context.Canceled) {
		t.Fatalf("取消しの誤りを期待しました: %v", err)
	}
	if res.Status["read"] != StatusCancelled {
		t.Fatalf("cancelled を期待しました: %v", res.Status)
	}
}

// {"責務":{"TestAfterOrdersWithoutData":"afterで、データが無くても順序が守られることを確かめる"},
//
//	"処理":["afterで後のノードを先のノードに依存させる","両方が成功し、終了の値が得られることを見る"]}
func TestAfterOrdersWithoutData(t *testing.T) {
	f := mustParse(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"first","type":"mod","mod":"m","action":"echo","inputs":{"v":1}},
		         {"id":"second","type":"mod","mod":"m","action":"echo","inputs":{"v":2},"after":["first"]},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"second.v","to":"end.v"}]}`)
	res, err := f.Run(context.Background(), fakeInvoker{}, map[string]any{})
	if err != nil {
		t.Fatal(err)
	}
	if res.Status["first"] != StatusSucceeded || res.Status["second"] != StatusSucceeded {
		t.Fatalf("状態が違います: %v", res.Status)
	}
	if res.Output["v"] != 2.0 {
		t.Fatalf("終了の値が違います: %v", res.Output)
	}
}
