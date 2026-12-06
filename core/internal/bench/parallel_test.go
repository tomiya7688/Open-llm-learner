package bench

import (
	"context"
	"encoding/json"
	"fmt"
	"strconv"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"sleepInvoker":"試験用に、状態を持たない呼出し口。問題の番号で待ち時間を変え、完了の順番を入れ替える"},
//
//	"補足":"同時に呼ばれても競合しないよう、共有の変数を書き換えない"}
type sleepInvoker struct{}

// {"責務":{"Invoke":"問題の番号に応じて待ち、ok と番号を text で返す"},
//
//	"引数":{"ctx":"未使用","t":"呼出先","input":"入力"},"戻り値":{"output":"{text}のJSON"}}
func (sleepInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	var in map[string]any
	if err := json.Unmarshal(input, &in); err != nil {
		return nil, err
	}
	n, _ := strconv.Atoi(strings.TrimPrefix(lastUser(in), "q"))
	time.Sleep(time.Duration(10-n) * 3 * time.Millisecond)
	return json.Marshal(map[string]any{"text": fmt.Sprintf("ok%d", n)})
}

// {"責務":{"countingInvoker":"試験用に、同時に呼ばれている数の最大を数える呼出し口（並列の確認用）"},
//
//	"フィールド":{"inflight":"今呼ばれている数","peak":"同時の最大","mu":"上の2つを守る鍵"}}
type countingInvoker struct {
	mu       sync.Mutex
	inflight int
	peak     int
}

// {"責務":{"Invoke":"呼ばれている数を数えながら、sleepInvoker と同じ答えを返す"},
//
//	"引数":{"ctx":"文脈","t":"呼出先","input":"入力"},"戻り値":{"output":"{text}のJSON"}}
func (c *countingInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	c.mu.Lock()
	c.inflight++
	if c.inflight > c.peak {
		c.peak = c.inflight
	}
	c.mu.Unlock()
	defer func() {
		c.mu.Lock()
		c.inflight--
		c.mu.Unlock()
	}()
	return sleepInvoker{}.Invoke(ctx, t, input)
}

// {"責務":{"TestRunOptsParallelRunsConcurrently":"同時に解く数を2以上にすると、実際に同時に呼ばれることを確かめる（直列の実装では失敗する）"},
//
//	"引数":{"t":"テストの状態"}}
func TestRunOptsParallelRunsConcurrently(t *testing.T) {
	inv := &countingInvoker{}
	r := RunOpts(context.Background(), inv, orderedSuite(8), "llm.chat", RunOptions{Parallel: 4})
	if r.Passed != 8 {
		t.Fatalf("合格数が違います: %d", r.Passed)
	}
	if inv.peak < 2 {
		t.Fatalf("同時に呼ばれていません（最大 %d）", inv.peak)
	}
	if inv.peak > 4 {
		t.Fatalf("同時に解く数の上限を超えています（最大 %d）", inv.peak)
	}
}

// {"責務":{"orderedSuite":"試験用に、問題の番号ごとに答えが決まる定義を作る（問題 q0〜q(n-1)、答えは ok0〜）"},
//
//	"引数":{"n":"問題数"},"戻り値":{"s":"定義"}}
func orderedSuite(n int) Suite {
	s := Suite{ID: "parallel-demo"}
	for i := 0; i < n; i++ {
		s.Cases = append(s.Cases, Case{ID: fmt.Sprintf("c%d", i),
			Messages: []Message{{Role: "user", Content: fmt.Sprintf("q%d", i)}},
			Expect:   Expect{Type: ExpectContains, Value: fmt.Sprintf("ok%d", i)}})
	}
	return s
}

// {"責務":{"TestRunOptsParallelKeepsCaseOrder":"同時に解いても、結果は定義の問題の順に並び、全て合格になることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestRunOptsParallelKeepsCaseOrder(t *testing.T) {
	s := orderedSuite(8)
	r := RunOpts(context.Background(), sleepInvoker{}, s, "llm.chat", RunOptions{Parallel: 4})
	if len(r.Cases) != 8 || r.Passed != 8 {
		t.Fatalf("結果の数か合格数が違います: cases=%d passed=%d", len(r.Cases), r.Passed)
	}
	for i, c := range r.Cases {
		if c.ID != fmt.Sprintf("c%d", i) {
			t.Fatalf("結果の順番が定義と違います（%d 番目が %s）", i, c.ID)
		}
		if c.DurationMS <= 0 {
			t.Fatalf("問題 %s の所要時間が記録されていません", c.ID)
		}
	}
	if r.AverageDurationMS() <= 0 {
		t.Fatal("平均所要時間が記録されていません")
	}
}

// {"責務":{"TestRunOptsParallelMatchesSequential":"同時に解く数を変えても、合格の内容と順番が同じになることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestRunOptsParallelMatchesSequential(t *testing.T) {
	s := orderedSuite(6)
	one := RunOpts(context.Background(), sleepInvoker{}, s, "llm.chat", RunOptions{Parallel: 1})
	many := RunOpts(context.Background(), sleepInvoker{}, s, "llm.chat", RunOptions{Parallel: 3})
	if one.Passed != many.Passed || len(one.Cases) != len(many.Cases) {
		t.Fatalf("同時に解く数で結果が変わりました: %d/%d と %d/%d", one.Passed, len(one.Cases), many.Passed, len(many.Cases))
	}
	for i := range one.Cases {
		if one.Cases[i].ID != many.Cases[i].ID || one.Cases[i].Passed != many.Cases[i].Passed {
			t.Fatalf("%d 番目の結果が違います", i)
		}
	}
}

// {"責務":{"TestRunOptsParallelStopsInOrderOnCancel":"同時に解く時に期限が切れても、残す結果は定義の順の先頭だけで、飛び番にならないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestRunOptsParallelStopsInOrderOnCancel(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Millisecond)
	defer cancel()
	s := orderedSuite(10)
	r := RunOpts(ctx, sleepInvoker{}, s, "llm.chat", RunOptions{Parallel: 3})
	if len(r.Cases) >= 10 {
		t.Fatalf("期限切れなのに全問が結果に入りました（%d 件）", len(r.Cases))
	}
	for i, c := range r.Cases {
		if c.ID != fmt.Sprintf("c%d", i) {
			t.Fatalf("結果が飛び番になりました（%d 番目が %s）", i, c.ID)
		}
	}
}

// {"責務":{"TestAverageDurationWithoutCases":"所要時間が無い結果の平均は0になることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestAverageDurationWithoutCases(t *testing.T) {
	if (Report{}).AverageDurationMS() != 0 {
		t.Fatal("問題が無い結果の平均が0ではありません")
	}
}
