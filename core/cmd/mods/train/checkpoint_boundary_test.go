package main

import (
	"context"
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestNoCheckpointWhenDisabled":"checkpoint_every が 0 の時は途中の状態（checkpoint.pt）を作らないことを確かめる"},
//
//	"処理":["checkpoint_every を 0 にして学習し、checkpoint.pt が無いことを確かめる"]}
func TestNoCheckpointWhenDisabled(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 10, "checkpoint_every": 0, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	if _, err := os.Stat(filepath.Join(dir, "checkpoint.pt")); !os.IsNotExist(err) {
		t.Fatalf("checkpoint_every 0 なのに checkpoint.pt がある（err=%v）", err)
	}
}

// {"責務":{"TestResumeWithoutCheckpointEqualsFreshRun":"途中の状態が無いフォルダで再開しても、最初からの学習と同じ結果になることを確かめる"},
//
//	"処理":["チェックポイントの無いフォルダで resume を true にして学習し、同じ設定の一度の学習と検証の損失を比べる"]}
func TestResumeWithoutCheckpointEqualsFreshRun(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	run := func(dir string, resume bool) float64 {
		req := map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2, "n_layer": 1,
			"context": 16, "batch_size": 4, "steps": 20, "seed": 5, "device": "cpu", "resume": resume}
		in, _ := json.Marshal(req)
		raw, err := runTrainer(context.Background(), "train", in)
		if err != nil {
			t.Fatalf("学習に失敗: %v", err)
		}
		var r struct {
			ValidLoss float64 `json:"valid_loss"`
		}
		if err := json.Unmarshal(raw, &r); err != nil {
			t.Fatal(err)
		}
		return r.ValidLoss
	}
	fresh := run(filepath.Join(t.TempDir(), "fresh"), false)
	resumed := run(filepath.Join(t.TempDir(), "empty-resume"), true)
	if math.Abs(fresh-resumed) > 1e-6 {
		t.Fatalf("途中の状態が無い再開が、最初からの学習と違う: %v と %v", fresh, resumed)
	}
}
