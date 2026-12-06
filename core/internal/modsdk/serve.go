// Package modsdk は、Goで書くMODの共通部分（hello・invoke・shutdownへの応答）を提供する。
// 設計: docs/mod-protocol-v1.md
package modsdk

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"Handler":"動作の処理を表す（入力を受け、出力か誤りを返す）"},
//
//	"引数":{"ctx":"取消しの文脈","input":"入力（JSON）"},"戻り値":{"output":"出力（JSON）","err":"誤り"}}
type Handler func(ctx context.Context, input json.RawMessage) (json.RawMessage, error)

// {"責務":{"CodedError":"符号つきの誤りを表す（MODが決める符号を返すため）"},
//
//	"フィールド":{"Code":"誤りの符号","Message":"説明"}}
type CodedError struct {
	Code    string
	Message string
}

// {"責務":{"CodedError.Error":"誤りを文字列にする"},"戻り値":{"text":"符号と説明"}}
func (e *CodedError) Error() string {
	return fmt.Sprintf("%s: %s", e.Code, e.Message)
}

// {"責務":{"Serve":"標準入出力でMODプロトコルを話し、動作を呼び出す（終了まで戻らない）"},
//
//	"処理":["helloに対応版で応答する","invokeは動作の処理を呼び、結果か誤りを返す","shutdownにはshutdown_ackで応じて終わる"],
//	"引数":{"id":"MODのid","version":"MODの版","handlers":"動作名→処理"},
//	"副作用":"標準入出力を使う。終了時にプロセスを終わらせる"}
func Serve(id, version string, handlers map[string]Handler) {
	reader := protocol.NewReader(os.Stdin)
	writer := protocol.NewWriter(os.Stdout)
	for {
		msg, err := reader.Next()
		if err != nil {
			return
		}
		switch msg.Type {
		case protocol.TypeHello:
			_ = writer.Write(protocol.Message{Type: protocol.TypeHello, Protocol: protocol.Version,
				Mod: &protocol.Identity{ID: id, Version: version}})
		case protocol.TypeInvoke:
			// 呼出ごとに別の処理で返す（読み取りを止めないため）
			go run(writer, handlers, msg)
		case protocol.TypeShutdown:
			_ = writer.Write(protocol.Message{Type: protocol.TypeShutdownAck})
			os.Exit(0)
		}
	}
}

// {"責務":{"run":"1件の呼出を処理し、result か error を書き戻す"},
//
//	"処理":["動作を探す（無ければ ACTION_NOT_FOUND）","処理して結果か誤りを書く"],
//	"引数":{"w":"出力の口","handlers":"動作の表","msg":"invoke"}}
func run(w *protocol.Writer, handlers map[string]Handler, msg protocol.Message) {
	h, ok := handlers[msg.Action]
	if !ok {
		_ = w.Write(protocol.Message{Type: protocol.TypeError, ID: msg.ID,
			Error: &protocol.Error{Code: "ACTION_NOT_FOUND", Message: "動作 " + msg.Action + " はありません"}})
		return
	}
	ctx := context.WithValue(context.Background(), emitKey{}, emitter{w: w, id: msg.ID})
	out, err := h(ctx, msg.Input)
	if err != nil {
		code, text := "MOD_ERROR", err.Error()
		var ce *CodedError
		if errors.As(err, &ce) {
			code, text = ce.Code, ce.Message
		}
		_ = w.Write(protocol.Message{Type: protocol.TypeError, ID: msg.ID,
			Error: &protocol.Error{Code: code, Message: text}})
		return
	}
	_ = w.Write(protocol.Message{Type: protocol.TypeResult, ID: msg.ID, Output: out})
}

// 文脈に載せる、イベントの送り先（呼出しごとに決まる）。
type emitKey struct{}

// emitter は、1件の呼出しのイベントを書き戻す先を表す。
type emitter struct {
	w  *protocol.Writer
	id string
}

// {"責務":{"Emit":"処理中の呼出しに、進捗などのイベントを1件送る（Coreの実行記録に残る）"},
//
//	"処理":["文脈から、送り先（呼出しの番号と出力の口）を取り出す","内容をJSONにして event を書く"],
//	"引数":{"ctx":"Handler に渡された文脈","name":"イベント名（progress・log など）","data":"内容（JSONにできる値）"},
//	"エラー":{"error":"呼出しの文脈でない・JSONにできない・書けない"},
//	"補足":"イベントは届かなくても結果には影響しない。内容は Core が解釈しない"}
func Emit(ctx context.Context, name string, data any) error {
	e, ok := ctx.Value(emitKey{}).(emitter)
	if !ok {
		return fmt.Errorf("Emit は呼出しの処理の中でだけ使えます")
	}
	raw, err := json.Marshal(data)
	if err != nil {
		return err
	}
	return e.w.Write(protocol.Message{Type: protocol.TypeEvent, ID: e.id, Event: name, Data: raw})
}
