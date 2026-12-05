// 参照用MOD「official.llm」。OpenAI互換の /v1/chat/completions を呼び、本文を返す（llama.cpp の llama-server などに対応）。
// 設計: docs/mod-package-v1.md（権限 host.network を宣言する）
package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"main":"official.llm を起動し、chat に応答する"},
//
//	"処理":["chatを登録する","標準入出力でMODプロトコルを話す"]}
func main() {
	modsdk.Serve("official.llm", "0.1.0", map[string]modsdk.Handler{
		"chat": chat,
	})
}

// {"責務":{"chatRequest":"chat動作の入力（endpointは例: http://127.0.0.1:8081）"},
//
//	"フィールド":{"Endpoint":"サーバーの場所","Messages":"会話（role と content）","MaxTokens":"生成の上限",
//	  "Temperature":"温度"}}
type chatRequest struct {
	Endpoint    string           `json:"endpoint"`
	Messages    []map[string]any `json:"messages"`
	MaxTokens   int              `json:"max_tokens"`
	Temperature float64          `json:"temperature"`
}

// {"責務":{"chat":"会話をサーバーへ送り、返った本文を返す"},
//
//	"処理":["入力を読む（endpoint と messages は必須）","/v1/chat/completions へ POST する",
//	  "本文を取り出す（空で finish_reason が length なら上限を上げるよう誤りにする）"],
//	"引数":{"ctx":"期限と取消し","input":"chatRequest の JSON"},"戻り値":{"output":"{text, finish_reason}"},
//	"エラー":{"*modsdk.CodedError":"入力の誤り、サーバーの誤り、本文が空"}}
func chat(ctx context.Context, input json.RawMessage) (json.RawMessage, error) {
	var req chatRequest
	if err := json.Unmarshal(input, &req); err != nil || req.Endpoint == "" || len(req.Messages) == 0 {
		return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: "endpoint と messages が必要です"}
	}
	body, err := json.Marshal(map[string]any{
		"messages":    req.Messages,
		"max_tokens":  req.MaxTokens,
		"temperature": req.Temperature,
	})
	if err != nil {
		return nil, err
	}
	url := strings.TrimRight(req.Endpoint, "/") + "/v1/chat/completions"
	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(body))
	if err != nil {
		return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: "endpoint が不正です"}
	}
	httpReq.Header.Set("Content-Type", "application/json")
	// 進捗を Core へ送る（実行記録に残る。送れなくても結果には影響しない）
	_ = modsdk.Emit(ctx, "status", map[string]any{"phase": "request", "messages": len(req.Messages), "max_tokens": req.MaxTokens})
	resp, err := http.DefaultClient.Do(httpReq)
	if err != nil {
		return nil, &modsdk.CodedError{Code: "UPSTREAM_UNAVAILABLE", Message: fmt.Sprintf("サーバーに接続できません: %v", err)}
	}
	defer resp.Body.Close()
	raw, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, &modsdk.CodedError{Code: "UPSTREAM_ERROR", Message: "応答を読めません"}
	}
	_ = modsdk.Emit(ctx, "status", map[string]any{"phase": "response", "http_status": resp.StatusCode, "bytes": len(raw)})
	if resp.StatusCode/100 != 2 {
		return nil, &modsdk.CodedError{Code: "UPSTREAM_ERROR", Message: fmt.Sprintf("サーバーが %d を返しました", resp.StatusCode)}
	}
	return parseChat(raw)
}

// {"責務":{"parseChat":"OpenAI互換の応答から本文と終了理由を取り出す"},
//
//	"処理":["choices[0] を読む","本文が空で finish_reason が length なら、上限を上げるよう誤りにする","それ以外は本文を返す"],
//	"引数":{"raw":"応答のJSON"},"戻り値":{"output":"{text, finish_reason}"},
//	"エラー":{"*modsdk.CodedError":"応答の形が不正、または本文が空"}}
func parseChat(raw []byte) (json.RawMessage, error) {
	var out struct {
		Choices []struct {
			Message struct {
				Content string `json:"content"`
			} `json:"message"`
			FinishReason string `json:"finish_reason"`
		} `json:"choices"`
	}
	if err := json.Unmarshal(raw, &out); err != nil || len(out.Choices) == 0 {
		return nil, &modsdk.CodedError{Code: "UPSTREAM_ERROR", Message: "応答の形が不正です"}
	}
	choice := out.Choices[0]
	if choice.Message.Content == "" && choice.FinishReason == "length" {
		return nil, &modsdk.CodedError{Code: "CONTENT_EMPTY",
			Message: "本文が空です（上限に達しました）。max_tokens を増やしてください"}
	}
	return json.Marshal(map[string]string{"text": choice.Message.Content, "finish_reason": choice.FinishReason})
}
