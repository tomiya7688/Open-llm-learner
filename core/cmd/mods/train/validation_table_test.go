package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestTrainInputsAreInvalid":"学習の入力の誤り（範囲外・未知の名前・型の違い）が、どれも INVALID_INPUT で止まることを表で確かめる"},
//
//	"処理":["一つずつ不正な値を入れた入力を作り、学習を始める前に INVALID_INPUT になることを確かめる"]}
func TestTrainInputsAreInvalid(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	cases := []struct {
		name  string
		extra map[string]any
	}{
		{"steps が 0", map[string]any{"steps": 0}},
		{"steps が上限超え", map[string]any{"steps": 1000001}},
		{"arch が不明", map[string]any{"arch": "mamba"}},
		{"method が不明", map[string]any{"method": "rmsprop"}},
		{"device が不明", map[string]any{"device": "tpu"}},
		{"lr が 0", map[string]any{"lr": 0}},
		{"lr が 1 以上", map[string]any{"lr": 1.0}},
		{"valid_fraction が 0.5", map[string]any{"valid_fraction": 0.5}},
		{"lora_rank が d_model 超え", map[string]any{"lora_rank": 17}},
		{"resume が文字列", map[string]any{"resume": "yes"}},
		{"checkpoint_every が負", map[string]any{"checkpoint_every": -1}},
		{"context が上限超え", map[string]any{"context": 2000}},
		{"seed が負", map[string]any{"seed": -1}},
		{"d_model が n_head で割れない", map[string]any{"d_model": 15, "n_head": 2}},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			dir := t.TempDir()
			req := map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2, "n_layer": 1,
				"context": 16, "batch_size": 4, "steps": 5, "device": "cpu"}
			for k, v := range c.extra {
				req[k] = v
			}
			in, _ := json.Marshal(req)
			_, err := runTrainer(context.Background(), "train", in)
			requireCode(t, err, "INVALID_INPUT")
		})
	}
}
