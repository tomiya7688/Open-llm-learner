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

// {"責務":{"TestArtifactMismatchIsInvalidInput":"構造の合わない成果物と、必要な file の無い成果物を、INVALID_INPUT として返すことを確かめる"},
//
//	"処理":["学習して成果物を作る","config.json の d_model を書き換えて evaluate し、INVALID_INPUT を確かめる","model.pt を消して evaluate し、INVALID_INPUT を確かめる"]}
func TestArtifactMismatchIsInvalidInput(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	expectInvalid := func(name string) {
		t.Helper()
		ev, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
		_, err := runTrainer(context.Background(), "evaluate", ev)
		var coded *modsdk.CodedError
		if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
			t.Fatalf("%s は INVALID_INPUT になるはず: %v", name, err)
		}
	}
	cfgPath := filepath.Join(dir, "config.json")
	raw, _ := os.ReadFile(cfgPath)
	var cfg map[string]any
	_ = json.Unmarshal(raw, &cfg)
	cfg["d_model"] = 32
	changed, _ := json.Marshal(cfg)
	if err := os.WriteFile(cfgPath, changed, 0o644); err != nil {
		t.Fatal(err)
	}
	expectInvalid("構造の違う config.json")
	if err := os.WriteFile(cfgPath, raw, 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.Remove(filepath.Join(dir, "model.pt")); err != nil {
		t.Fatal(err)
	}
	expectInvalid("model.pt の無い成果物")
}
