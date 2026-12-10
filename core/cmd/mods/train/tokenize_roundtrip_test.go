package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

// {"責務":{"TestTokenizeOverGo":"Go の入口から tokenize と detokenize を呼び、文字列と ID の往復が戻ることを確かめる"},
//
//	"処理":["小さな tokenizer.json を一時フォルダに置く","tokenize で ID にする","detokenize で元の文字列に戻す"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに tokenizer.json を書く（テスト終了時に消える）",
//	"エラー":"往復が一致しない、または入口が失敗した時は失敗させる"}
func TestTokenizeOverGo(t *testing.T) {
	dir := t.TempDir()
	tj := `{"model":{"type":"BPE","vocab":{"a":0,"b":1,"c":2,"ab":3,"abc":4},"merges":["a b","ab c"]}}`
	if err := os.WriteFile(filepath.Join(dir, "tokenizer.json"), []byte(tj), 0o600); err != nil {
		t.Fatal(err)
	}
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "text": "abc"})
	res, err := runTrainer(context.Background(), "tokenize", req)
	if err != nil {
		t.Fatalf("tokenize: %v", err)
	}
	var enc struct {
		IDs []int `json:"ids"`
	}
	if err := json.Unmarshal(res, &enc); err != nil {
		t.Fatalf("結果の読み取り: %v", err)
	}
	if !reflect.DeepEqual(enc.IDs, []int{4}) {
		t.Fatalf("ID が違います: %v", enc.IDs)
	}
	back, _ := json.Marshal(map[string]any{"model_dir": dir, "ids": enc.IDs})
	res, err = runTrainer(context.Background(), "detokenize", back)
	if err != nil {
		t.Fatalf("detokenize: %v", err)
	}
	var dec struct {
		Text string `json:"text"`
	}
	if err := json.Unmarshal(res, &dec); err != nil {
		t.Fatalf("結果の読み取り: %v", err)
	}
	if dec.Text != "abc" {
		t.Fatalf("文字列が戻りません: %q", dec.Text)
	}
}
