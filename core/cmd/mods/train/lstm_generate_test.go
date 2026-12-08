package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestLSTMGenerateAndEvaluate":"LSTM の成果物が、指定の数だけ続きを生成し、評価の bytes をデータの大きさと一致させることを確かめる"},
//
//	"処理":["LSTM を小さく学習する","指定の長さで生成し、新しい token の数と文の先頭（プロンプト）を確かめる","評価の bytes をデータの大きさと比べる"]}
func TestLSTMGenerateAndEvaluate(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	model := filepath.Join(t.TempDir(), "lstm")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, model, map[string]any{"steps": 5})); err != nil {
		t.Fatalf("LSTM の学習に失敗: %v", err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": model, "prompt": "the ", "max_new_tokens": 10,
		"temperature": 0, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "generate", gen)
	if err != nil {
		t.Fatalf("LSTM の生成に失敗: %v", err)
	}
	var g struct {
		Text      string `json:"text"`
		NewTokens int    `json:"new_tokens"`
	}
	if err := json.Unmarshal(raw, &g); err != nil {
		t.Fatal(err)
	}
	if g.NewTokens != 10 || !strings.HasPrefix(g.Text, "the ") {
		t.Fatalf("LSTM の生成が指定どおりでない: new_tokens=%d text=%q", g.NewTokens, g.Text)
	}
	info, err := os.Stat(data)
	if err != nil {
		t.Fatal(err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": model, "dataset": data, "device": "cpu"})
	raw, err = runTrainer(context.Background(), "evaluate", ev)
	if err != nil {
		t.Fatalf("LSTM の評価に失敗: %v", err)
	}
	var e struct {
		Bytes int64 `json:"bytes"`
	}
	if err := json.Unmarshal(raw, &e); err != nil {
		t.Fatal(err)
	}
	if e.Bytes != info.Size() {
		t.Fatalf("LSTM の評価の bytes がデータの大きさと違う: %d と %d", e.Bytes, info.Size())
	}
}
