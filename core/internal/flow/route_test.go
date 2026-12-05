package flow

import (
	"context"
	"fmt"
	"strings"
	"testing"
	"time"
)

// 失敗するmodと、その後段（set・end）を持つFlowを作る。edges は呼出し側が決める。
func errorRouteFlow(edges string) string {
	return fmt.Sprintf(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"m","type":"mod","mod":"m","action":"echo","inputs":{"value":"ok"}},
		         {"id":"h","type":"set","key":"failed"},
		         {"id":"end","type":"end"}],
		"edges":[%s]}`, edges)
}

// {"責務":{"TestErrorRouteHandlesFailure":"失敗を error の出力で受け、Flowが続いて終わることを確かめる"},
//
//	"処理":["常に失敗するmodの error を set へ流す","成功して、set の値に code と message が入ることを見る"]}
func TestErrorRouteHandlesFailure(t *testing.T) {
	src := errorRouteFlow(`{"from":"m.error","to":"h.value"},{"from":"h.value","to":"end.value"}`)
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	res, err := f.Run(context.Background(), flakyInvoker{fails: 100, calls: &calls}, nil)
	if err != nil {
		t.Fatalf("error の経路で続くはずが失敗しました: %v", err)
	}
	got, ok := res.Output["value"].(map[string]any)
	if !ok || got["code"] != StatusFailed || !strings.Contains(fmt.Sprint(got["message"]), "一時的な失敗") {
		t.Fatalf("error の内容が違います: %v", res.Output)
	}
}

// {"責務":{"TestErrorWithoutRouteFails":"error の出力が無い失敗は、従来どおりFlowを失敗させることを確かめる"},
//
//	"処理":["error の出力を使わないFlowで失敗するmodを実行する","失敗になることを見る"]}
func TestErrorWithoutRouteFails(t *testing.T) {
	src := errorRouteFlow(`{"from":"m.value","to":"end.value"}`)
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	if _, err := f.Run(context.Background(), flakyInvoker{fails: 100, calls: &calls}, nil); err == nil {
		t.Fatal("error の経路が無いのに成功しました")
	}
}

// {"責務":{"TestCancelDoesNotRoute":"取消しは error の経路に乗らず、Flowが止まることを確かめる"},
//
//	"処理":["取消し済みの文脈で、error の経路があるFlowを実行する","経路へ流れず失敗になることを見る"]}
func TestCancelDoesNotRoute(t *testing.T) {
	src := errorRouteFlow(`{"from":"m.error","to":"h.value"},{"from":"h.value","to":"end.value"}`)
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	calls := 0
	if _, err := f.Run(ctx, flakyInvoker{fails: 0, calls: &calls}, nil); err == nil {
		t.Fatal("取消し済みなのに成功しました")
	}
}

// {"責務":{"TestErrorPortOnlyOnFailingNodes":"error の出力を、失敗しないノード（set など）に付けると検査で拒否することを確かめる"},
//
//	"処理":["set ノードの error の出力を流すエッジを読ませる","誤りになることを見る"]}
func TestErrorPortOnlyOnFailingNodes(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"s","type":"set","key":"k"},{"id":"end","type":"end"}],
		"edges":[{"from":"s.error","to":"end.value"}]}`
	if _, err := Parse([]byte(src)); err == nil {
		t.Fatal("set の error が通りました")
	}
}

// {"責務":{"TestPerAttemptTimeout":"制限時間は試行ごとに区切られ、再試行のたびに新しく数えられることを確かめる"},
//
//	"処理":["止まって返らない呼出し口に、timeout_ms 50 と retry 2 を付けて実行する","3回とも制限時間で切れ、全体はその合計より短いことを見る"]}
func TestPerAttemptTimeout(t *testing.T) {
	src := retryFlow(`,"timeout_ms":50,"retry":{"max":2}`)
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	start := time.Now()
	_, err = f.Run(context.Background(), fakeInvoker{block: true}, nil)
	elapsed := time.Since(start)
	if err == nil || !strings.Contains(err.Error(), "3 回試行") {
		t.Fatalf("err = %v", err)
	}
	if elapsed < 150*time.Millisecond || elapsed > 5*time.Second {
		t.Fatalf("試行の区切りが違います: %v", elapsed)
	}
}

// {"責務":{"TestCallRunsSubflow":"call ノードが body のFlowを入力付きで実行し、その出力を後段へ渡すことを確かめる"},
//
//	"処理":["echoを含む body を持つ call を置く","入力の text が body を通って end へ届くことを見る"]}
func TestCallRunsSubflow(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"c","type":"call","body":{"format":"open-llm-learner.flow","format_version":"1",
		            "nodes":[{"id":"bs","type":"start"},{"id":"bm","type":"mod","mod":"m","action":"echo"},{"id":"be","type":"end"}],
		            "edges":[{"from":"bs.text","to":"bm.text"},{"from":"bm.text","to":"be.text"}]}},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.text","to":"c.text"},{"from":"c.text","to":"end.text"}]}`
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	res, err := f.Run(context.Background(), flakyInvoker{calls: &calls}, map[string]any{"text": "abc"})
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["text"] != "abc" || calls != 1 {
		t.Fatalf("output=%v calls=%d", res.Output, calls)
	}
}

// {"責務":{"TestCallNeedsBody":"call に body が無い、または body が不正な時は検査で拒否することを確かめる"},
//
//	"処理":["body の無い call を読ませる","誤りになることを見る"]}
func TestCallNeedsBody(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"c","type":"call"},{"id":"end","type":"end"}],"edges":[]}`
	if _, err := Parse([]byte(src)); err == nil {
		t.Fatal("body の無い call が通りました")
	}
}
