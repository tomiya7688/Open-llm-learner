// 参照用MOD「official.file」。ファイルを読む動作を提供する（権限: host.filesystem.read）。
// 設計: docs/mod-package-v1.md
package main

import (
	"context"
	"encoding/json"
	"errors"
	"os"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"main":"official.file を起動し、read_text に応答する"},
//
//	"処理":["read_textを登録する","標準入出力でMODプロトコルを話す"]}
func main() {
	modsdk.Serve("official.file", "0.1.0", map[string]modsdk.Handler{
		"read_text": readText,
	})
}

// {"責務":{"readText":"指定したパスのファイルを読み、本文を返す"},
//
//	"処理":["入力のpathを取り出す","ファイルを読む","textとして返す"],
//	"引数":{"ctx":"取消しの文脈","input":"{path}"},"戻り値":{"output":"{text}"},
//	"エラー":{"FILE_NOT_FOUND":"ファイルが無い","INVALID_INPUT":"pathが無い"}}
func readText(_ context.Context, input json.RawMessage) (json.RawMessage, error) {
	var in struct {
		Path string `json:"path"`
	}
	if err := json.Unmarshal(input, &in); err != nil || in.Path == "" {
		return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: "path が必要です"}
	}
	data, err := os.ReadFile(in.Path)
	if errors.Is(err, os.ErrNotExist) {
		return nil, &modsdk.CodedError{Code: "FILE_NOT_FOUND", Message: in.Path + " が見つかりません"}
	}
	if err != nil {
		return nil, err
	}
	return json.Marshal(map[string]string{"text": string(data)})
}
