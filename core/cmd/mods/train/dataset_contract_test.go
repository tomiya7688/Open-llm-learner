package main

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"TestDatasetContractIsRecorded":"データ契約を付けた学習の成果物に契約が記録され、型の違う契約は INVALID_INPUT になることを確かめる"},
//
//	"処理":["inputs.text が string の契約で学習し、config.json に id が残ることを確かめる","inputs.text の型が違う契約を拒否することを確かめる"]}
func TestDatasetContractIsRecorded(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu",
		"dataset_contract": map[string]any{"id": "official.dataset.language-text.v1",
			"inputs": map[string]any{"text": map[string]any{"type": "string"}}}})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("契約つきの学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "config.json"))
	if err != nil {
		t.Fatalf("config.json が無い: %v", err)
	}
	var meta struct {
		Contract struct {
			ID string `json:"id"`
		} `json:"dataset_contract"`
	}
	if err := json.Unmarshal(raw, &meta); err != nil || meta.Contract.ID != "official.dataset.language-text.v1" {
		t.Fatalf("契約の id が記録されていない: %v / %s", err, raw)
	}
	bad, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": filepath.Join(t.TempDir(), "bad"),
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu",
		"dataset_contract": map[string]any{"id": "x", "inputs": map[string]any{"text": map[string]any{"type": "number"}}}})
	_, err = runTrainer(context.Background(), "train", bad)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("型の違う契約は INVALID_INPUT になるはず: %v", err)
	}
}
