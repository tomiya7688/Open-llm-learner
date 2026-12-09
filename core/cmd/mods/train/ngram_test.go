package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestNgramTrainThenEvaluate":"n-gram の学習と評価を Go の入口から行い、困惑度が返ることを確かめる"},
//
//	"処理":["学習データを一時フォルダに書く","ngram_train と ngram_evaluate を runTrainer で呼ぶ","評価結果に perplexity があることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし"}
func TestNgramTrainThenEvaluate(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("abcabcabcabc"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "order": 3})
	if _, err := runTrainer(context.Background(), "ngram_train", train); err != nil {
		t.Fatalf("ngram_train: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "ngram_evaluate", ev)
	if err != nil {
		t.Fatalf("ngram_evaluate: %v", err)
	}
	var got map[string]any
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if _, ok := got["perplexity"]; !ok {
		t.Fatalf("perplexity が返っていません: %s", res)
	}
}

// {"責務":{"TestNgramReportOverGo":"Go の入口から N-gram の報告（ngram_report）が正解率を返すことを確かめる"},
//
//	"処理":["周期のあるデータで ngram_train を実行する","同じデータで ngram_report を実行し、accuracy が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・報告の失敗、または accuracy が無い場合はテストを失敗させる"}
func TestNgramReportOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("abcabcabcabc"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "order": 3})
	if _, err := runTrainer(context.Background(), "ngram_train", train); err != nil {
		t.Fatalf("ngram_train: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "ngram_report", ev)
	if err != nil {
		t.Fatalf("ngram_report: %v", err)
	}
	var got map[string]any
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if _, ok := got["accuracy"]; !ok {
		t.Fatalf("accuracy が返っていません: %s", res)
	}
}
