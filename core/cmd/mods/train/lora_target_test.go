package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestLoRATargetAllTrainsAdaptersOnly":"lora_target が all の学習は、全結合の補正だけを学習し、成果物は通常の重みで評価と生成ができることを確かめる"}}
func TestLoRATargetAllTrainsAdaptersOnly(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	base := filepath.Join(t.TempDir(), "base")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": base, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("基の学習に失敗: %v", err)
	}
	dir := filepath.Join(t.TempDir(), "all")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu",
		"init_model_dir": base, "lora_rank": 2, "lora_target": "all"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("全結合の LoRA の学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "train_log.json"))
	if err != nil {
		t.Fatalf("train_log.json が無い: %v", err)
	}
	var log struct {
		Parameters int64 `json:"parameters"`
		Trainable  int64 `json:"trainable_parameters"`
	}
	if err := json.Unmarshal(raw, &log); err != nil {
		t.Fatal(err)
	}
	if log.Trainable <= 0 || log.Trainable >= log.Parameters {
		t.Fatalf("学習する数が全体の範囲に入らない: %d / %d", log.Trainable, log.Parameters)
	}
	cfg := readConfigMap(t, dir)
	if cfg["lora_target"] != "all" {
		t.Fatalf("成果物に lora_target が記録されない: %v", cfg["lora_target"])
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the quick",
		"max_new_tokens": 4, "temperature": 0, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "generate", gen); err != nil {
		t.Fatalf("成果物の生成に失敗（補正を戻し忘れた可能性）: %v", err)
	}
}

// {"責務":{"TestLoRATargetLSTMAllIsInvalid":"lstm に lora_target が all を指定すると INVALID_INPUT になることを確かめる（lstm は出力層だけ）"}}
func TestLoRATargetLSTMAllIsInvalid(t *testing.T) {
	requireTorch(t)
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": filepath.Join(t.TempDir(), "lstm"),
		"arch": "lstm", "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2,
		"device": "cpu", "lora_rank": 2, "lora_target": "all"})
	_, err := runTrainer(context.Background(), "train", in)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("lstm の all が INVALID_INPUT にならない: %v", err)
	}
}

// {"責務":{"TestLoRATargetUnknownIsInvalid":"lora_target に知らない名前を指定すると INVALID_INPUT になることを確かめる"}}
func TestLoRATargetUnknownIsInvalid(t *testing.T) {
	requireTorch(t)
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": filepath.Join(t.TempDir(), "x"),
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2,
		"device": "cpu", "lora_rank": 2, "lora_target": "attention"})
	_, err := runTrainer(context.Background(), "train", in)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("未知の lora_target が INVALID_INPUT にならない: %v", err)
	}
}
