package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestTrainLogRecordsTiming":"学習の記録に、使った device・時間・1秒あたりの step が残ることを確かめる"},
//
//	"処理":["小さく学習する","train_log.json を読み、device・seconds・steps_per_second が正しく入ることを確かめる"]}
func TestTrainLogRecordsTiming(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "train_log.json"))
	if err != nil {
		t.Fatalf("train_log.json が無い: %v", err)
	}
	var log struct {
		Device         string  `json:"device"`
		Seconds        float64 `json:"seconds"`
		StepsPerSecond float64 `json:"steps_per_second"`
	}
	if err := json.Unmarshal(raw, &log); err != nil {
		t.Fatalf("train_log.json の形が不正: %v", err)
	}
	if log.Device != "cpu" || log.Seconds <= 0 || log.StepsPerSecond <= 0 {
		t.Fatalf("記録が正しくない: %+v", log)
	}
}
