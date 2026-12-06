package flow

import (
	"context"
	"encoding/json"
	"errors"
	"sync"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 2回の呼出しが揃うまで待つ呼出し口。逐次に実行すると揃わず、待ち切って失敗する。
type barrierInvoker struct {
	mu  sync.Mutex
	n   int
	all chan struct{}
}

// {"責務":{"Invoke":"2件の呼出しが同時に来たことを確かめてから、入力を返す"},
//
//	"処理":["呼出しを数え、2件揃ったら全体を解放する","揃わないまま3秒過ぎたら誤りにする（逐次の実行）"],
//	"引数":{"ctx":"期限","t":"呼出先","input":"入力"},"戻り値":{"output":"入力"},"エラー":{"error":"揃わなかった時"}}
func (b *barrierInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	b.mu.Lock()
	b.n++
	if b.n == 2 {
		close(b.all)
	}
	b.mu.Unlock()
	select {
	case <-b.all:
		return input, nil
	case <-time.After(3 * time.Second):
		return nil, errors.New("逐次の実行です")
	}
}

// {"責務":{"TestIndependentNodesRunConcurrently":"依存のない2つのmodが同時に呼ばれることを確かめる"},
//
//	"処理":["start から2つの mod を並べ、end の2つの入力へ流す","2件が同時に呼ばれて揃い、結果が両方入ることを見る"]}
func TestIndependentNodesRunConcurrently(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"a","type":"mod","mod":"m","action":"echo","inputs":{"v":"1"}},
		         {"id":"b","type":"mod","mod":"m","action":"echo","inputs":{"v":"2"}},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"a.v","to":"end.x"},{"from":"b.v","to":"end.y"}]}`
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	inv := &barrierInvoker{all: make(chan struct{})}
	res, err := f.Run(context.Background(), inv, nil)
	if err != nil {
		t.Fatalf("同時実行になっていません: %v", err)
	}
	if res.Output["x"] != "1" || res.Output["y"] != "2" {
		t.Fatalf("output = %v", res.Output)
	}
}

// {"責務":{"TestDependentNodesStillWait":"依存のあるノードは、前の結果が出てから動くことを確かめる"},
//
//	"処理":["a → b の依存を作り、a の結果を b へ流す","b の入力に a の結果が入っていることを見る"]}
func TestDependentNodesStillWait(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"a","type":"mod","mod":"m","action":"echo","inputs":{"v":"first"}},
		         {"id":"b","type":"mod","mod":"m","action":"echo"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"a.v","to":"b.v"},{"from":"b.v","to":"end.v"}]}`
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	res, err := f.Run(context.Background(), fakeCounter(&calls), nil)
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["v"] != "first" || calls != 2 {
		t.Fatalf("output=%v calls=%d", res.Output, calls)
	}
}

// {"責務":{"fakeCounter":"呼出し回数を数え、入力をそのまま返す試験用の呼出し口を作る"},
//
//	"引数":{"calls":"呼出し回数の記録先"},"戻り値":{"inv":"呼出し口"}}
func fakeCounter(calls *int) Invoker {
	return counterInvoker{calls: calls}
}

// 呼出し回数を数える呼出し口（同時実行の試験には使わない）。
type counterInvoker struct{ calls *int }

// {"責務":{"Invoke":"呼出しを数え、入力をそのまま返す"},"引数":{"ctx":"未使用","t":"呼出先","input":"入力"},"戻り値":{"output":"入力"}}
func (c counterInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	*c.calls++
	return input, nil
}

// {"責務":{"TestMaxParallelLimitsConcurrency":"同時実行の上限が効き、上限1では揃わず、上限2以上では揃うことを確かめる"},
//
//	"処理":["上限1で並列の Flow を実行すると、2件は揃わず失敗する","上限2で実行すると揃って成功する"]}
func TestMaxParallelLimitsConcurrency(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"a","type":"mod","mod":"m","action":"echo","inputs":{"v":"1"}},
		         {"id":"b","type":"mod","mod":"m","action":"echo","inputs":{"v":"2"}},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"a.v","to":"end.x"},{"from":"b.v","to":"end.y"}]}`
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	if _, err := f.RunWith(context.Background(), &barrierInvoker{all: make(chan struct{})}, nil, 1); err == nil {
		t.Fatal("上限1なのに2件が同時に呼ばれました")
	}
	res, err := f.RunWith(context.Background(), &barrierInvoker{all: make(chan struct{})}, nil, 2)
	if err != nil {
		t.Fatalf("上限2では成功するはずです: %v", err)
	}
	if res.Output["x"] != "1" || res.Output["y"] != "2" {
		t.Fatalf("output = %v", res.Output)
	}
}
