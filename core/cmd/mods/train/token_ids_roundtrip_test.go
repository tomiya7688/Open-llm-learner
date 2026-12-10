package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestTokenIdsGenerateOverGo":"Go の入口から、ID の成果物（tokenizer: ids）に prompt_ids で生成し、続きの ID を受け取ること、文字列の入力が拒否されることを確かめる"},
//
//	"処理":["小さい Transformer を学習する","config.json に tokenizer: ids を書き足す（語彙 256 のまま）","prompt_ids で生成し、続きの長さを見る","文字列の prompt が拒否されることを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに成果物を書く（テスト終了時に消える）",
//	"エラー":"学習・生成が失敗、続きの長さが期待と違う、または文字列が通ってしまう時は失敗させる"}
func TestTokenIdsGenerateOverGo(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("train: %v", err)
	}
	// 語彙 256 のままの成果物を、ID の成果物として扱う（語彙の大きさは一致する）
	cfgPath := filepath.Join(dir, "config.json")
	raw, err := os.ReadFile(cfgPath)
	if err != nil {
		t.Fatal(err)
	}
	var cfg map[string]any
	if err := json.Unmarshal(raw, &cfg); err != nil {
		t.Fatal(err)
	}
	cfg["tokenizer"] = "ids"
	b, _ := json.Marshal(cfg)
	if err := os.WriteFile(cfgPath, b, 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt_ids": []int{1, 2, 3},
		"max_new_tokens": 4, "device": "cpu", "seed": 0})
	res, err := runTrainer(context.Background(), "generate", req)
	if err != nil {
		t.Fatalf("generate（prompt_ids）: %v", err)
	}
	var out struct {
		ContinuationIDs []int `json:"continuation_ids"`
	}
	if err := json.Unmarshal(res, &out); err != nil {
		t.Fatalf("結果の読み取り: %v", err)
	}
	if len(out.ContinuationIDs) != 4 {
		t.Fatalf("続きの長さが期待と違います: %d", len(out.ContinuationIDs))
	}
	text, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "abc", "max_new_tokens": 2, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "generate", text); err == nil ||
		!strings.Contains(err.Error(), "ID") {
		t.Fatalf("ID の成果物に文字列の prompt が通ってしまいました: %v", err)
	}
}
