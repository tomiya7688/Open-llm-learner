// 参照用MOD「official.text」。文字列を加工する動作を提供する（権限は不要）。
// 設計: docs/mod-package-v1.md
package main

import (
	"context"
	"encoding/json"
	"strings"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"main":"official.text を起動し、upper に応答する"},
//
//	"処理":["upperを登録する","標準入出力でMODプロトコルを話す"]}
func main() {
	modsdk.Serve("official.text", "0.1.0", map[string]modsdk.Handler{
		"upper": upper,
	})
}

// {"責務":{"upper":"textを大文字にして返す"},
//
//	"処理":["入力のtextを取り出す","英字を大文字にする"],
//	"引数":{"ctx":"取消しの文脈","input":"{text}"},"戻り値":{"output":"{text}"}}
func upper(_ context.Context, input json.RawMessage) (json.RawMessage, error) {
	var in struct {
		Text string `json:"text"`
	}
	if err := json.Unmarshal(input, &in); err != nil {
		return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: "text が必要です"}
	}
	return json.Marshal(map[string]string{"text": strings.ToUpper(in.Text)})
}
