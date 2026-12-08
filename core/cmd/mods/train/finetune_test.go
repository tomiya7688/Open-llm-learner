package main

import (
	"context"
	"encoding/json"
	"errors"
	"path/filepath"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"TestFineTuneStartsFromModel":"既存の成果物から微調整を始められ、構造が違う時は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["小さく学習して成果物を作る","その重みを出発点に、同じ構造で学習できることを確かめる","構造（d_model）の違う出発点を拒否することを確かめる"]}
func TestFineTuneStartsFromModel(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	base := filepath.Join(t.TempDir(), "base")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": base, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("基になる学習に失敗: %v", err)
	}
	tuned := filepath.Join(t.TempDir(), "tuned")
	ft, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": tuned, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu", "init_model_dir": base})
	if _, err := runTrainer(context.Background(), "train", ft); err != nil {
		t.Fatalf("微調整に失敗: %v", err)
	}
	bad, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": filepath.Join(t.TempDir(), "bad"),
		"d_model": 32, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 5,
		"device": "cpu", "init_model_dir": base})
	_, err := runTrainer(context.Background(), "train", bad)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("構造の違う出発点は INVALID_INPUT になるはず: %v", err)
	}
}
