// Package event は、MODが呼出しの途中で送る進捗・ログなどのイベントを、
// 呼出し元（Flow など）へ届けるための型と口を提供する。
// 設計: docs/mod-protocol-v1.md（Events）・docs/flow-v1-draft.md（実行記録）
package event

import (
	"context"
	"encoding/json"
	"sync"
	"time"
)

// {"責務":{"Event":"MODが送った1件のイベント（名前・内容・受け取った時刻）を表す"},
//
//	"フィールド":{"Name":"イベント名（progress・log など。MODが決める）","Data":"内容（不透明なJSON・Coreは解釈しない）",
//	  "At":"Coreが受け取った時刻（UTC）"}}
type Event struct {
	Name string          `json:"name"`
	Data json.RawMessage `json:"data,omitempty"`
	At   time.Time       `json:"at"`
}

// Sink は、イベントを1件受け取る関数。同じ呼出しのイベントは、届いた順に呼ばれる。
type Sink func(Event)

// 文脈に載せる、イベントの受け口の鍵。
type sinkKey struct{}

// {"責務":{"WithSink":"文脈に、イベントの受け口を載せる（この文脈で呼ばれるMODのイベントが届く）"},
//
//	"引数":{"ctx":"元の文脈","s":"受け口"},"戻り値":{"ctx":"受け口を載せた文脈"}}
func WithSink(ctx context.Context, s Sink) context.Context {
	return context.WithValue(ctx, sinkKey{}, s)
}

// {"責務":{"From":"文脈の受け口を取り出す（無ければ nil）"},
//
//	"引数":{"ctx":"文脈"},"戻り値":{"s":"受け口（無ければ nil）"}}
func From(ctx context.Context) Sink {
	s, _ := ctx.Value(sinkKey{}).(Sink)
	return s
}

// Collector は、イベントを上限まで集める受け口。上限を超えたイベントは数えるだけで捨てる。
// 並行に届くイベントを安全に集めるため、鍵で守る。
type Collector struct {
	mu      sync.Mutex
	limit   int
	events  []Event
	dropped int
}

// {"責務":{"NewCollector":"上限を決めて、イベントを集める器を作る"},"引数":{"limit":"保存する上限（件数）"},"戻り値":{"c":"集める器"}}
func NewCollector(limit int) *Collector {
	return &Collector{limit: limit}
}

// {"責務":{"Sink":"この器へイベントを入れる受け口を返す"},"戻り値":{"s":"受け口"},
//
//	"処理":["上限内なら保存する","上限を超えたら捨てて、捨てた件数を数える"],"副作用":"器の中身を変える"}
func (c *Collector) Sink() Sink {
	return func(e Event) {
		c.mu.Lock()
		defer c.mu.Unlock()
		if len(c.events) < c.limit {
			c.events = append(c.events, e)
			return
		}
		c.dropped++
	}
}

// {"責務":{"Snapshot":"集めたイベントの写しと、捨てた件数を返す"},
//
//	"戻り値":{"events":"届いた順のイベント（写し）","dropped":"上限を超えて捨てた件数"}}
func (c *Collector) Snapshot() ([]Event, int) {
	c.mu.Lock()
	defer c.mu.Unlock()
	out := make([]Event, len(c.events))
	copy(out, c.events)
	return out, c.dropped
}
