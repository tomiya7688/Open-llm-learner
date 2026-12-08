package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestGenerateIsReproducible":"同じ seed と温度なら生成が一致し、seed を変えると違う続きになることを確かめる"},
//
//	"処理":["小さく学習して成果物を作る","温度を変えた生成を、同じ seed で二回行って一致を確かめる","別の seed で違う結果になることを確かめる"]}
func TestGenerateIsReproducible(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	gen := func(seed int, temp float64) string {
		t.Helper()
		req, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the ", "max_new_tokens": 24,
			"temperature": temp, "seed": seed, "device": "cpu"})
		res, err := runTrainer(context.Background(), "generate", req)
		if err != nil {
			t.Fatalf("生成に失敗: %v", err)
		}
		var out struct {
			Continuation string `json:"continuation"`
		}
		if err := json.Unmarshal(res, &out); err != nil {
			t.Fatalf("結果の形が不正: %v", err)
		}
		return out.Continuation
	}
	for _, temp := range []float64{0, 0.7, 1.2} {
		a, b := gen(7, temp), gen(7, temp)
		if a != b {
			t.Fatalf("temperature %v で同じ seed の結果が一致しない: %q / %q", temp, a, b)
		}
	}
	if gen(7, 1.0) == gen(8, 1.0) {
		t.Fatalf("seed を変えても同じ続きになった（乱数が使われていない疑い）")
	}
}
