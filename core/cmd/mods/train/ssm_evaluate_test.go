package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestSsmTrainThenEvaluateOverGo":"Go の入口から SSM の学習と評価（ssm_evaluate）が往復し、困惑度が返ることを確かめる"},
//
//	"処理":["周期のある文字列で ssm_train を実行する","同じデータで ssm_evaluate を実行し、perplexity が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・評価の失敗、または perplexity が無い場合はテストを失敗させる"}
func TestSsmTrainThenEvaluateOverGo(t *testing.T) {
	requireTorch(t)
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("abcabcabcabc\nabcabcabcabc\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "dim": 8, "epochs": 2, "lr": 0.05})
	if _, err := runTrainer(context.Background(), "ssm_train", train); err != nil {
		t.Fatalf("ssm_train: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "ssm_evaluate", ev)
	if err != nil {
		t.Fatalf("ssm_evaluate: %v", err)
	}
	var got map[string]any
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if _, ok := got["perplexity"]; !ok {
		t.Fatalf("perplexity が返っていません: %s", res)
	}
}
