package main

import (
	"context"
	"encoding/json"
	"math"
	"path/filepath"
	"testing"
)

// {"責務":{"TestSGDResumeMatchesFreshRun":"手法 sgd でも、途中から再開した学習が一度の学習と一致することを確かめる（運動量の状態も保存される）"},
//
//	"処理":["sgd で 40 step 学習した結果と、20 step で止めて再開した結果の検証の損失を比べる"]}
func TestSGDResumeMatchesFreshRun(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	valid := func(raw json.RawMessage) float64 {
		var r struct {
			ValidLoss float64 `json:"valid_loss"`
		}
		if err := json.Unmarshal(raw, &r); err != nil {
			t.Fatal(err)
		}
		return r.ValidLoss
	}
	freshDir := filepath.Join(t.TempDir(), "fresh")
	fresh, err := runTrainer(context.Background(), "train", lstmTrainInput(data, freshDir, map[string]any{"steps": 40, "method": "sgd"}))
	if err != nil {
		t.Fatalf("一度の学習に失敗: %v", err)
	}
	dir := filepath.Join(t.TempDir(), "resumed")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 20, "method": "sgd", "checkpoint_every": 10})); err != nil {
		t.Fatalf("途中までの学習に失敗: %v", err)
	}
	resumed, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 40, "method": "sgd", "resume": true, "checkpoint_every": 10}))
	if err != nil {
		t.Fatalf("再開に失敗: %v", err)
	}
	if math.Abs(valid(fresh)-valid(resumed)) > 1e-6 {
		t.Fatalf("sgd の再開の結果が一度の学習と違う: fresh=%v resumed=%v", valid(fresh), valid(resumed))
	}
}
