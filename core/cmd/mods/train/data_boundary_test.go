package main

import (
	"context"
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestPerplexityIsExpOfLoss":"評価の複雑さ（perplexity）が、損失の指数と一致することを確かめる"},
//
//	"処理":["小さく学習して評価し、perplexity と exp(loss) を比べる"]}
func TestPerplexityIsExpOfLoss(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	model := trainTinyModel(t, data)
	in, _ := json.Marshal(map[string]any{"model_dir": model, "dataset": data, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "evaluate", in)
	if err != nil {
		t.Fatalf("評価に失敗: %v", err)
	}
	var r struct {
		Loss       float64 `json:"loss"`
		Perplexity float64 `json:"perplexity"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	if math.Abs(r.Perplexity-math.Exp(r.Loss)) > 1e-6*math.Max(1, r.Perplexity) {
		t.Fatalf("perplexity が exp(loss) と違う: %v と %v", r.Perplexity, math.Exp(r.Loss))
	}
}

// {"責務":{"TestNonUTF8CorpusTrains":"UTF-8 でない学習データも、バイトの語彙として学習できることを確かめる"},
//
//	"処理":["UTF-8 として正しくないバイト列で学習し、成功して bytes が記録されることを確かめる"]}
func TestNonUTF8CorpusTrains(t *testing.T) {
	requireTorch(t)
	raw := make([]byte, 600)
	for i := range raw {
		raw[i] = byte(0x80 + i%64)
	}
	data := filepath.Join(t.TempDir(), "binary.txt")
	if err := os.WriteFile(data, raw, 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(t.TempDir(), "m")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out,
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 3, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("UTF-8 でないデータの学習に失敗: %v", err)
	}
	// 学習に使ったバイト数は学習の記録（train_log.json）に残る
	logRaw, err := os.ReadFile(filepath.Join(out, "train_log.json"))
	if err != nil {
		t.Fatal(err)
	}
	var r struct {
		TrainBytes int `json:"train_bytes"`
	}
	if err := json.Unmarshal(logRaw, &r); err != nil {
		t.Fatal(err)
	}
	if r.TrainBytes <= 0 {
		t.Fatalf("学習に使ったバイト数が記録されていない: %d", r.TrainBytes)
	}
}

// {"責務":{"TestLSTMFineTuneFromLSTM":"LSTM の成果物を、同じ構造の LSTM で微調整できることと、lr を変えた再開が拒否されることを確かめる"},
//
//	"処理":["LSTM を学習し、init_model_dir に渡して微調整する","同じ出力先で lr を変えて再開し、INVALID_INPUT になることを確かめる"]}
func TestLSTMFineTuneFromLSTM(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	src := filepath.Join(t.TempDir(), "lstm")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, src, map[string]any{"steps": 3})); err != nil {
		t.Fatalf("LSTM の学習に失敗: %v", err)
	}
	ft, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": filepath.Join(t.TempDir(), "ft"),
		"init_model_dir": src, "arch": "lstm", "d_model": 16, "n_head": 2, "n_layer": 1,
		"context": 16, "batch_size": 4, "steps": 3, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", ft); err != nil {
		t.Fatalf("同じ構造の LSTM の微調整に失敗: %v", err)
	}
	dir := filepath.Join(t.TempDir(), "resume")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 3, "checkpoint_every": 2, "lr": 0.003})); err != nil {
		t.Fatalf("途中までの学習に失敗: %v", err)
	}
	other := lstmTrainInput(data, dir, map[string]any{"steps": 6, "resume": true, "lr": 0.001})
	_, err := runTrainer(context.Background(), "train", other)
	requireCode(t, err, "INVALID_INPUT")
}
