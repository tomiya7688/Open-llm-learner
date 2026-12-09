package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestAgentRunOverGo":"agent_run を Go の入口から呼び、結果の状態と steps が返ることを確かめる（N-gram の成果物は学習して使う）"},
//
//	"処理":["N-gram の成果物を学習する","agent_run を runTrainer で呼ぶ","status と steps の形を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに学習データと成果物を書く"}}
func TestAgentRunOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("ACTION: abc FINAL: abc ACTION: abc "), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "order": 4})
	if _, err := runTrainer(context.Background(), "ngram_train", train); err != nil {
		t.Fatalf("ngram_train: %v", err)
	}
	req, _ := json.Marshal(map[string]any{"goal": "abc を答える", "model_dir": out, "max_steps": 2, "max_new_tokens": 16, "seed": 0})
	res, err := runTrainer(context.Background(), "agent_run", req)
	if err != nil {
		t.Fatalf("agent_run: %v", err)
	}
	var got struct {
		Status string           `json:"status"`
		Steps  []map[string]any `json:"steps"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.Status != "final" && got.Status != "max_steps" {
		t.Fatalf("status が想定外です: %s", res)
	}
	if len(got.Steps) > 2 {
		t.Fatalf("上限を超えたステップ数です: %s", res)
	}
}

// {"責務":{"TestAgentRunRejectsBadInputOverGo":"agent_run の不正な入力を、INVALID_INPUT として拒否することを確かめる"},
//
//	"処理":["model_dir の無い要求を送る","エラーになることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"なし"}}
func TestAgentRunRejectsBadInputOverGo(t *testing.T) {
	req, _ := json.Marshal(map[string]any{"goal": "x"})
	if _, err := runTrainer(context.Background(), "agent_run", req); err == nil {
		t.Fatal("model_dir の無い要求が拒否されていません")
	}
}
