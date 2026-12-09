package main

import (
	"context"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"
)

// {"責務":{"TestOpenAICompatCheckOverGo":"Go の入口から openai_compat_check と openai_compat_eval を通し、偽のランタイムの本文で一致の件数が正しく数えられることを確かめる"},
//
//	"処理":["ループバックに偽のランタイムを立て、プロンプトに応じた本文を返す","一致する案件と一致しない案件を含む要求を作る","openai_compat_check で一致の件数と失敗の番号を得る","openai_compat_eval で比較表の一行（kind は external）を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"ループバックの一時サーバーを立てる（テスト終了時に閉じる）",
//	"エラー":"件数や失敗の番号、比較表の内容が期待と違えば失敗させる"}
func TestOpenAICompatCheckOverGo(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		raw, _ := io.ReadAll(r.Body)
		var body struct {
			Messages []struct {
				Content string `json:"content"`
			} `json:"messages"`
		}
		_ = json.Unmarshal(raw, &body)
		text := "はい"
		if len(body.Messages) > 0 && body.Messages[0].Content == "挨拶" {
			text = "こんにちは"
		}
		_ = json.NewEncoder(w).Encode(map[string]any{
			"choices": []map[string]any{{"message": map[string]any{"content": text}}},
		})
	}))
	defer srv.Close()
	cases := []map[string]any{
		{"prompt": "挨拶", "expect": "こんにちは"},
		{"prompt": "挨拶", "expect": "さようなら"},
		{"prompt": "挨拶", "expect": "こんにちは"},
	}
	req, _ := json.Marshal(map[string]any{"base_url": srv.URL, "model": "local-test", "cases": cases})
	res, err := runTrainer(context.Background(), "openai_compat_check", req)
	if err != nil {
		t.Fatalf("openai_compat_check: %v", err)
	}
	var chk struct {
		Passed int   `json:"passed"`
		Total  int   `json:"total"`
		Failed []int `json:"failed"`
	}
	if err := json.Unmarshal(res, &chk); err != nil {
		t.Fatalf("検査の読込み: %v %s", err, res)
	}
	if chk.Passed != 2 || chk.Total != 3 || len(chk.Failed) != 1 || chk.Failed[0] != 1 {
		t.Fatalf("検査の結果が期待と違います: %s", res)
	}
	ev, _ := json.Marshal(map[string]any{"base_url": srv.URL, "model": "local-test", "cases": cases})
	res, err = runTrainer(context.Background(), "openai_compat_eval", ev)
	if err != nil {
		t.Fatalf("openai_compat_eval: %v", err)
	}
	var row struct {
		Label  string `json:"label"`
		Kind   string `json:"kind"`
		Passed int    `json:"passed"`
		Total  int    `json:"total"`
	}
	if err := json.Unmarshal(res, &row); err != nil || row.Label != "local-test" || row.Kind != "external" || row.Passed != 2 || row.Total != 3 {
		t.Fatalf("比較表の行が期待と違います: %v %s", err, res)
	}
}
