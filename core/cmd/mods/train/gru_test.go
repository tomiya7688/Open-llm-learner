package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestGRUTrainsAndGenerates":"GRU の言語モデルは、有限の損失で学習し、成果物から生成できることを確かめる（Transformer 以外の系列モデル）"}}
func TestGRUTrainsAndGenerates(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "gru")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "arch": "gru",
		"d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("GRU の学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "train_log.json"))
	if err != nil {
		t.Fatalf("train_log.json が無い: %v", err)
	}
	var log struct {
		ValidLoss float64 `json:"valid_loss"`
	}
	if err := json.Unmarshal(raw, &log); err != nil {
		t.Fatal(err)
	}
	if log.ValidLoss <= 0 {
		t.Fatalf("検証の損失が有限で正になっていない: %v", log.ValidLoss)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the quick",
		"max_new_tokens": 4, "temperature": 0, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "generate", gen); err != nil {
		t.Fatalf("GRU の生成に失敗: %v", err)
	}
}

// {"責務":{"TestGRURejectsAllTarget":"GRU に lora_target が all を指定すると INVALID_INPUT になることを確かめる（GRU は出力層だけ）"}}
func TestGRURejectsAllTarget(t *testing.T) {
	requireTorch(t)
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": filepath.Join(t.TempDir(), "g"),
		"arch": "gru", "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2,
		"device": "cpu", "lora_rank": 2, "lora_target": "all"})
	_, err := runTrainer(context.Background(), "train", in)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("gru の all が INVALID_INPUT にならない: %v", err)
	}
}
