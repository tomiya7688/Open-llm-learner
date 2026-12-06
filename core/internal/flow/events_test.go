package flow

import (
	"context"
	"encoding/json"
	"fmt"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 呼出しの文脈の受け口へ、指定の件数のイベントを送る呼出し口（イベントの記録の試験用）。
type eventInvoker struct{ n int }

// {"責務":{"Invoke":"文脈の受け口へ n 件の進捗を送り、入力をそのまま返す"},
//
//	"処理":["受け口があれば、進捗を n 件送る","入力を結果として返す"],
//	"引数":{"ctx":"文脈（受け口を含む）","t":"呼出先","input":"入力"},"戻り値":{"output":"入力"}}
func (e eventInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	if sink := event.From(ctx); sink != nil {
		for i := 0; i < e.n; i++ {
			sink(event.Event{Name: "progress", Data: json.RawMessage(fmt.Sprintf(`{"current":%d}`, i))})
		}
	}
	return input, nil
}

// {"責務":{"TestModEventsAreRecorded":"modノードのイベントが結果に載り、上限を超えた分は件数だけ数えられることを確かめる"},
//
//	"処理":["3件送る呼出しを実行し、3件が届いた順に載ることを見る",
//	  "上限を超える件数（250件）を送り、保存が200件・捨てが50件になることを見る"]}
func TestModEventsAreRecorded(t *testing.T) {
	src := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"m","type":"mod","mod":"x","action":"echo","inputs":{"v":"1"}},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"m.v","to":"end.v"}]}`
	f, err := Parse([]byte(src))
	if err != nil {
		t.Fatal(err)
	}
	res, err := f.Run(context.Background(), eventInvoker{n: 3}, nil)
	if err != nil {
		t.Fatal(err)
	}
	evs := res.Events["m"]
	if len(evs) != 3 || evs[2].Name != "progress" || string(evs[2].Data) != `{"current":2}` {
		t.Fatalf("イベント = %+v", evs)
	}
	if len(res.EventsDropped) != 0 {
		t.Fatalf("捨てたイベントは無いはずです: %v", res.EventsDropped)
	}

	res, err = f.Run(context.Background(), eventInvoker{n: 250}, nil)
	if err != nil {
		t.Fatal(err)
	}
	if len(res.Events["m"]) != maxNodeEvents || res.EventsDropped["m"] != 50 {
		t.Fatalf("保存 %d・捨て %d", len(res.Events["m"]), res.EventsDropped["m"])
	}
}
