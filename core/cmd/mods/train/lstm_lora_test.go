package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestLSTMWithLoRA":"LSTM でも LoRA（出力層）の学習と評価ができることを確かめる"},
//
//	"処理":["LSTM を lora_rank 付きで学習する","結果の成果物を評価し、通常の重みとして読めることを確かめる"]}
func TestLSTMWithLoRA(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "lstm")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "arch": "lstm",
		"d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu",
		"lora_rank": 2})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("LSTM の LoRA 学習に失敗: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "evaluate", ev); err != nil {
		t.Fatalf("LSTM の LoRA 成果物が評価できない: %v", err)
	}
}
