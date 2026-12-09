package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestCrfTrainThenReportOverGo":"Go の入口から CRF の学習と報告（crf_report）が動き、正解率と指標が返ることを確かめる"},
//
//	"処理":["空行で区切った系列の TSV で crf_train を実行する","同じデータで crf_report を実行し、accuracy と labels が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・報告の失敗、または accuracy か labels が無い場合はテストを失敗させる"}
func TestCrfTrainThenReportOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.tsv")
	seqs := "a\tB\nb\tI\n\nc\tO\nd\tO\n\n"
	if err := os.WriteFile(data, []byte(seqs), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "epochs": 5, "lr": 0.2})
	if _, err := runTrainer(context.Background(), "crf_train", train); err != nil {
		t.Fatalf("crf_train: %v", err)
	}
	rep, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "crf_report", rep)
	if err != nil {
		t.Fatalf("crf_report: %v", err)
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
