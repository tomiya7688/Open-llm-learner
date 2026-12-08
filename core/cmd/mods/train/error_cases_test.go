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

// {"責務":{"TestErrorCasesAreInvalidInput":"境界値・空のデータ・存在しない入力が、INVALID_INPUT として返ることを確かめる"},
//
//	"処理":["空のデータセットを拒否する","batch_size が 0 の設定を拒否する","steps が上限を超える設定を拒否する","存在しない out_dir の generate を拒否する"]}
func TestErrorCasesAreInvalidInput(t *testing.T) {
	requireTorch(t)
	empty := filepath.Join(t.TempDir(), "empty.txt")
	if err := os.WriteFile(empty, nil, 0o644); err != nil {
		t.Fatal(err)
	}
	cases := map[string]map[string]any{
		"空のデータ": {"dataset": empty, "out_dir": filepath.Join(t.TempDir(), "m"), "device": "cpu"},
		"batch_size が 0": {"dataset": writeCorpus(t), "out_dir": filepath.Join(t.TempDir(), "m"),
			"batch_size": 0, "device": "cpu"},
		"steps が上限を超える": {"dataset": writeCorpus(t), "out_dir": filepath.Join(t.TempDir(), "m"),
			"steps": 1000001, "device": "cpu"},
	}
	for name, req := range cases {
		in, _ := json.Marshal(req)
		_, err := runTrainer(context.Background(), "train", in)
		var coded *modsdk.CodedError
		if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
			t.Fatalf("%s は INVALID_INPUT になるはず: %v", name, err)
		}
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": filepath.Join(t.TempDir(), "nowhere"),
		"prompt": "a", "device": "cpu"})
	_, err := runTrainer(context.Background(), "generate", gen)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("存在しない成果物の generate は INVALID_INPUT になるはず: %v", err)
	}
}
