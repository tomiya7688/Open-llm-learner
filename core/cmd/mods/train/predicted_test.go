package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestEvaluateCountsPredictedTokens":"評価が、予測に使った文字の数（重なる窓を含む）を返すことを確かめる"},
//
//	"処理":["小さく学習して評価する","predicted_tokens が 0 より大きいことを確かめる（窓が重なるため、データの文字数とは一致しない）"]}
func TestEvaluateCountsPredictedTokens(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
	res, err := runTrainer(context.Background(), "evaluate", ev)
	if err != nil {
		t.Fatalf("評価に失敗: %v", err)
	}
	var out struct {
		Bytes     int64 `json:"bytes"`
		Predicted int64 `json:"predicted_tokens"`
	}
	if err := json.Unmarshal(res, &out); err != nil {
		t.Fatalf("結果の形が不正: %v", err)
	}
	if out.Predicted <= 0 {
		t.Fatalf("predicted_tokens が 0 以下です（データ %d 文字）", out.Bytes)
	}
}
