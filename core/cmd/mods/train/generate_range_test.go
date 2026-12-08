package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestGenerateInputRangesAreInvalid":"生成の入力の範囲外（温度・種・新しく作る数）と型の違いが、どれも INVALID_INPUT になることを表で確かめる"},
//
//	"処理":["一つずつ不正な値を入れた入力を作り、INVALID_INPUT になることを確かめる"]}
func TestGenerateInputRangesAreInvalid(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	cases := []struct {
		name  string
		extra map[string]any
	}{
		{"温度が負", map[string]any{"temperature": -1.0}},
		{"温度が文字列", map[string]any{"temperature": "hot"}},
		{"種が負", map[string]any{"seed": -1}},
		{"種が小数", map[string]any{"seed": 1.5}},
		{"種が上限超え", map[string]any{"seed": float64(1 << 54)}},
		{"新しく作る数が 0", map[string]any{"max_new_tokens": 0}},
		{"新しく作る数が上限超え", map[string]any{"max_new_tokens": 4097}},
		{"新しく作る数が文字列", map[string]any{"max_new_tokens": "4"}},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			req := map[string]any{"model_dir": model, "prompt": "the ", "max_new_tokens": 4, "device": "cpu"}
			for k, v := range c.extra {
				req[k] = v
			}
			in, _ := json.Marshal(req)
			_, err := runTrainer(context.Background(), "generate", in)
			requireCode(t, err, "INVALID_INPUT")
		})
	}
}
