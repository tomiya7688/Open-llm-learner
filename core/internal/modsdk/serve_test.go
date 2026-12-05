package modsdk

import (
	"bytes"
	"context"
	"encoding/json"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"TestEmitWritesEventsBeforeResult":"処理中のEmitが、同じ呼出しのeventとして結果より前に書かれることを確かめる"},
//
//	"処理":["進捗を2件送る動作を実行し、書かれた順（event・event・result）を見る","呼出しの文脈の外でEmitすると誤りになることを見る"]}
func TestEmitWritesEventsBeforeResult(t *testing.T) {
	var buf bytes.Buffer
	w := protocol.NewWriter(&buf)
	handlers := map[string]Handler{
		"work": func(ctx context.Context, input json.RawMessage) (json.RawMessage, error) {
			if err := Emit(ctx, "progress", map[string]int{"current": 1}); err != nil {
				return nil, err
			}
			if err := Emit(ctx, "log", map[string]string{"text": "ok"}); err != nil {
				return nil, err
			}
			return json.RawMessage(`{"done":true}`), nil
		},
	}
	run(w, handlers, protocol.Message{Type: protocol.TypeInvoke, ID: "inv-1", Action: "work"})

	r := protocol.NewReader(&buf)
	var types []string
	for i := 0; i < 3; i++ {
		msg, err := r.Next()
		if err != nil {
			t.Fatal(err)
		}
		if msg.ID != "inv-1" {
			t.Fatalf("呼出しの番号が違います: %+v", msg)
		}
		types = append(types, msg.Type)
		if msg.Type == protocol.TypeEvent && msg.Event == "progress" && string(msg.Data) != `{"current":1}` {
			t.Fatalf("内容が違います: %s", msg.Data)
		}
	}
	if len(types) != 3 || types[0] != protocol.TypeEvent || types[1] != protocol.TypeEvent || types[2] != protocol.TypeResult {
		t.Fatalf("書かれた順 = %v", types)
	}
	if err := Emit(context.Background(), "x", 1); err == nil {
		t.Fatal("呼出しの文脈の外のEmitは誤りのはずです")
	}
}

// {"責務":{"TestHandlerErrorStillReported":"Emitの後で誤りを返しても、誤りの応答が届くことを確かめる"},
//
//	"処理":["Emitして誤りを返す動作を実行する","errorの応答が書かれることを見る"]}
func TestHandlerErrorStillReported(t *testing.T) {
	var buf bytes.Buffer
	w := protocol.NewWriter(&buf)
	handlers := map[string]Handler{
		"bad": func(ctx context.Context, input json.RawMessage) (json.RawMessage, error) {
			_ = Emit(ctx, "log", "start")
			return nil, &CodedError{Code: "UPSTREAM_ERROR", Message: "失敗"}
		},
	}
	run(w, handlers, protocol.Message{Type: protocol.TypeInvoke, ID: "inv-2", Action: "bad"})
	r := protocol.NewReader(&buf)
	_, _ = r.Next()
	msg, err := r.Next()
	if err != nil {
		t.Fatal(err)
	}
	if msg.Type != protocol.TypeError || msg.Error == nil || msg.Error.Code != "UPSTREAM_ERROR" {
		t.Fatalf("誤りの応答 = %+v", msg)
	}
}
