package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestLinearTrainThenPredict":"線形分類の学習と予測を Go の入口から行い、ラベルが返ることを確かめる"},
//
//	"処理":["ラベル付きデータを一時フォルダに書く","linear_train と linear_predict を runTrainer で呼ぶ","予測のラベルが空でないことを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし"}
func TestLinearTrainThenPredict(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.tsv")
	if err := os.WriteFile(data, []byte("a\tred red apple\nb\tblue sky blue\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "dim": 64, "ngram_max": 2})
	if _, err := runTrainer(context.Background(), "linear_train", train); err != nil {
		t.Fatalf("linear_train: %v", err)
	}
	pred, _ := json.Marshal(map[string]any{"model_dir": out, "text": "red apple"})
	res, err := runTrainer(context.Background(), "linear_predict", pred)
	if err != nil {
		t.Fatalf("linear_predict: %v", err)
	}
	var got map[string]any
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got["label"] == "" || got["label"] == nil {
		t.Fatalf("label が返っていません: %s", res)
	}
}
