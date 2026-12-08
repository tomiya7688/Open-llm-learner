package main

import (
	"context"
	"encoding/json"
	"errors"
	"path/filepath"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"TestGenerateInputIsChecked":"generate の入力（prompt・max_new_tokens・temperature）の誤りが、INVALID_INPUT として返ることを確かめる"},
//
//	"処理":["小さく学習して成果物を作る","空の prompt、max_new_tokens の範囲外、負の temperature、範囲外の seed を、それぞれ拒否することを確かめる"]}
func TestGenerateInputIsChecked(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	bad := map[string]map[string]any{
		"空の prompt":            {"prompt": ""},
		"max_new_tokens が 0":   {"prompt": "a", "max_new_tokens": 0},
		"max_new_tokens が上限超え": {"prompt": "a", "max_new_tokens": 4097},
		"temperature が負":       {"prompt": "a", "temperature": -1.0},
		"seed が負":              {"prompt": "a", "seed": -1},
	}
	for name, extra := range bad {
		req := map[string]any{"model_dir": dir, "device": "cpu"}
		for k, v := range extra {
			req[k] = v
		}
		in, _ := json.Marshal(req)
		_, err := runTrainer(context.Background(), "generate", in)
		var coded *modsdk.CodedError
		if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
			t.Fatalf("%s は INVALID_INPUT になるはず: %v", name, err)
		}
	}
}
