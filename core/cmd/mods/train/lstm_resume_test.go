package main

import (
	"context"
	"encoding/json"
	"errors"
	"math"
	"path/filepath"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"validLossOf":"学習の結果（JSON）から検証の損失を取り出す補助（再開の試験で使う）"},
//
//	"処理":["JSON を解き、valid_loss を返す"],
//	"引数":{"t":"試験","raw":"学習の結果の JSON"},"戻り値":{"loss":"検証の損失（float64）"}}
func validLossOf(t *testing.T, raw json.RawMessage) float64 {
	t.Helper()
	var r struct {
		ValidLoss float64 `json:"valid_loss"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	return r.ValidLoss
}

// {"責務":{"lstmTrainInput":"LSTM の学習入力（JSON）を組み立てる補助"},
//
//	"処理":["共通の設定に追加の設定を足し、JSON にする"],
//	"引数":{"data":"学習データのパス","out":"成果物のフォルダ","extra":"追加の設定"},
//	"戻り値":"標準入力に渡す JSON"}
func lstmTrainInput(data, out string, extra map[string]any) json.RawMessage {
	req := map[string]any{"dataset": data, "out_dir": out, "arch": "lstm", "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "log_every": 10, "device": "cpu", "seed": 3}
	for k, v := range extra {
		req[k] = v
	}
	in, _ := json.Marshal(req)
	return in
}

// {"責務":{"TestLSTMResumeMatchesFreshRun":"LSTM でも、途中から再開した学習が一度の学習と一致することを確かめる（Transformer と同じ粒度）"},
//
//	"処理":["一度に 40 step 学習した結果と、20 step で止めて再開した結果の検証の損失を比べる"]}
func TestLSTMResumeMatchesFreshRun(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	freshDir := filepath.Join(t.TempDir(), "fresh")
	fresh, err := runTrainer(context.Background(), "train", lstmTrainInput(data, freshDir, map[string]any{"steps": 40}))
	if err != nil {
		t.Fatalf("一度の学習に失敗: %v", err)
	}
	dir := filepath.Join(t.TempDir(), "resumed")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 20, "checkpoint_every": 10})); err != nil {
		t.Fatalf("途中までの学習に失敗: %v", err)
	}
	resumed, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 40, "resume": true, "checkpoint_every": 10}))
	if err != nil {
		t.Fatalf("再開に失敗: %v", err)
	}
	if math.Abs(validLossOf(t, fresh)-validLossOf(t, resumed)) > 1e-6 {
		t.Fatalf("LSTM の再開の結果が一度の学習と違う: fresh=%v resumed=%v", validLossOf(t, fresh), validLossOf(t, resumed))
	}
}

// {"責務":{"TestLSTMResumeRejectsOtherStructure":"LSTM の途中の状態を、構造の違う設定で再開しようとした時は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["d_model の違う設定で再開し、INVALID_INPUT になることを確かめる"]}
func TestLSTMResumeRejectsOtherStructure(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 20, "checkpoint_every": 10})); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	_, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 40, "resume": true, "d_model": 32}))
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("LSTM の構造違いの再開は INVALID_INPUT になるはず: %v", err)
	}
}

// {"責務":{"TestLSTMFineTuneRejectsOtherArch":"LSTM の成果物を、Transformer の構造で微調整しようとした時は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["LSTM で学習した成果物を init_model_dir に渡し、arch を transformer にして INVALID_INPUT を確かめる"]}
func TestLSTMFineTuneRejectsOtherArch(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	src := filepath.Join(t.TempDir(), "lstm")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, src, map[string]any{"steps": 5})); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": filepath.Join(t.TempDir(), "ft"),
		"init_model_dir": src, "arch": "transformer", "d_model": 16, "n_head": 2, "n_layer": 1,
		"context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	_, err := runTrainer(context.Background(), "train", in)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("構造の違う微調整は INVALID_INPUT になるはず: %v", err)
	}
}
