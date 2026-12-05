package event

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestCollectorKeepsLimitAndCountsDropped":"上限まではイベントを保存し、超えた分は件数だけ数えることを確かめる"},
//
//	"処理":["上限2の器へ3件入れる","保存が2件、捨てた件数が1件であることを見る"]}
func TestCollectorKeepsLimitAndCountsDropped(t *testing.T) {
	c := NewCollector(2)
	s := c.Sink()
	for i := 0; i < 3; i++ {
		s(Event{Name: "progress", Data: json.RawMessage(`{"n":1}`)})
	}
	evs, dropped := c.Snapshot()
	if len(evs) != 2 || dropped != 1 {
		t.Fatalf("保存 %d 件・捨てた %d 件（期待 2・1）", len(evs), dropped)
	}
	if evs[0].Name != "progress" || string(evs[0].Data) != `{"n":1}` {
		t.Fatalf("内容が違います: %+v", evs[0])
	}
}

// {"責務":{"TestSinkFromContext":"文脈に載せた受け口が取り出せ、載せていなければ nil になることを確かめる"},
//
//	"処理":["受け口を載せずに取り出すと nil","載せた受け口を取り出して呼ぶと、同じ器に届く"]}
func TestSinkFromContext(t *testing.T) {
	if From(context.Background()) != nil {
		t.Fatal("載せていないのに受け口がある")
	}
	c := NewCollector(10)
	ctx := WithSink(context.Background(), c.Sink())
	From(ctx)(Event{Name: "log"})
	if evs, _ := c.Snapshot(); len(evs) != 1 || evs[0].Name != "log" {
		t.Fatalf("届いたイベント: %+v", evs)
	}
}
