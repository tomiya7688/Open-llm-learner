package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestLoRATrainsOnlyAdapters":"LoRA の学習で、学習するのは補正の行列だけになり、成果物は通常の重みとして評価できることを確かめる"},
//
//	"処理":["基の成果物を学習する","lora_rank を付けて微調整し、学習する数が全体より少ないことを確かめる","結果の成果物を評価し、通常の重みとして読めることを確かめる"]}
func TestLoRATrainsOnlyAdapters(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	base := filepath.Join(t.TempDir(), "base")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": base, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("基の学習に失敗: %v", err)
	}
	dir := filepath.Join(t.TempDir(), "lora")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu",
		"init_model_dir": base, "lora_rank": 2})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("LoRA の学習に失敗: %v", err)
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
		t.Fatalf("記録の形が不正: %v", err)
	}
	if log.Trainable <= 0 || log.Trainable >= log.Parameters {
		t.Fatalf("学習する数が全体と合わない: trainable=%d parameters=%d", log.Trainable, log.Parameters)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "evaluate", ev); err != nil {
		t.Fatalf("LoRA の成果物が通常の重みとして読めない: %v", err)
	}
}
