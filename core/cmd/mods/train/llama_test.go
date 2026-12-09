package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestLlamaTrainsAndGenerates":"llama の構造は、学習が有限の損失で終わり、成果物から生成できることを確かめる"}}
func TestLlamaTrainsAndGenerates(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "llama")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "arch": "llama",
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("llama の学習に失敗: %v", err)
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
		t.Fatalf("llama の生成に失敗: %v", err)
	}
}

// {"責務":{"TestLlamaLoRAAllAdaptersOnly":"llama に lora_target が all を指定すると、全結合の補正だけを学習し、成果物が通常の重みで生成できることを確かめる"}}
func TestLlamaLoRAAllAdaptersOnly(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	base := filepath.Join(t.TempDir(), "base")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": base, "arch": "llama",
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 3, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("基の学習に失敗: %v", err)
	}
	dir := filepath.Join(t.TempDir(), "lora")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "arch": "llama",
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 3, "device": "cpu",
		"init_model_dir": base, "lora_rank": 2, "lora_target": "all"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("llama の全結合の LoRA の学習に失敗: %v", err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the quick",
		"max_new_tokens": 4, "temperature": 0, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "generate", gen); err != nil {
		t.Fatalf("成果物の生成に失敗: %v", err)
	}
}

// {"責務":{"TestLlamaRejectsOddHeadDim":"llama で頭の次元が奇数の設定は INVALID_INPUT になることを確かめる（RoPE は偶数の次元が要る）"}}
func TestLlamaRejectsOddHeadDim(t *testing.T) {
	requireTorch(t)
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": filepath.Join(t.TempDir(), "o"),
		"arch": "llama", "d_model": 12, "n_head": 4, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu"})
	_, err := runTrainer(context.Background(), "train", in)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("頭の次元が奇数でも INVALID_INPUT にならない: %v", err)
	}
}
