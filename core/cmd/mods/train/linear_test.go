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

// {"責務":{"TestLinearReportOverGo":"Go の入口から線形分類の報告（linear_report）が正解率と指標を返すことを確かめる"},
//
//	"処理":["二つのラベルのデータで linear_train を実行する","同じデータで linear_report を実行し、accuracy と labels が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・報告の失敗、または accuracy か labels が無い場合はテストを失敗させる"}
func TestLinearReportOverGo(t *testing.T) {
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
	rep, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "linear_report", rep)
	if err != nil {
		t.Fatalf("linear_report: %v", err)
	}
	var got map[string]any
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if _, ok := got["accuracy"]; !ok {
		t.Fatalf("accuracy が返っていません: %s", res)
	}
	if _, ok := got["labels"]; !ok {
		t.Fatalf("labels が返っていません: %s", res)
	}
}
