package main

import (
	"context"
	"encoding/json"
	"math"
	"path/filepath"
	"testing"
)

// {"責務":{"TestSGDTrainsAndIsFinite":"学習手法 sgd で学習が最後まで進み、検証の損失が有限な値になることを確かめる"},
//
//	"処理":["method を sgd にして 20 step 学習し、検証の損失が有限であることを確かめる"]}
func TestSGDTrainsAndIsFinite(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "sgd")
	out, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 20, "method": "sgd"}))
	if err != nil {
		t.Fatalf("sgd の学習に失敗: %v", err)
	}
	var r struct {
		ValidLoss float64 `json:"valid_loss"`
	}
	if err := json.Unmarshal(out, &r); err != nil {
		t.Fatal(err)
	}
	if math.IsNaN(r.ValidLoss) || math.IsInf(r.ValidLoss, 0) {
		t.Fatalf("sgd の検証の損失が有限でない: %v", r.ValidLoss)
	}
}

// {"責務":{"TestUnknownMethodIsInvalid":"知らない学習手法の名前は INVALID_INPUT で止まり、学習を始めないことを確かめる"},
//
//	"処理":["method に rmsprop を渡し、INVALID_INPUT になることを確かめる"]}
func TestUnknownMethodIsInvalid(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "unknown")
	_, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 5, "method": "rmsprop"}))
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestResumeRejectsOtherMethod":"途中の状態を、学習手法の違う設定で再開しようとした時は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["adamw で 20 step 学習して途中の状態を残し、sgd で再開して INVALID_INPUT になることを確かめる"]}
func TestResumeRejectsOtherMethod(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 20, "checkpoint_every": 10})); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	_, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 40, "resume": true, "method": "sgd"}))
	requireCode(t, err, "INVALID_INPUT")
}
