package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestJudgmentAndTableFlowOverGo":"Go の入口から、判断の学習と詳細の報告、データ検査、評価の表が通ることを確かめる"},
//
//	"処理":["ラベル付きデータを書いて dataset_check で検査する","judgment_train で学習し、judgment_report で詳細を読む","n-gram を学習し eval_table で同じデータの表を読む"],
//	"引数":{"t":"Go の試験の管理者"},"戻り値":{},"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
func TestJudgmentAndTableFlowOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "judge.tsv")
	if err := os.WriteFile(data, []byte("good\tgreat product\nbad\tawful thing\ngood\tnice and fine\nbad\tbroken junk\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	check, _ := json.Marshal(map[string]any{"kind": "labelled", "path": data})
	raw, err := runTrainer(context.Background(), "dataset_check", check)
	if err != nil {
		t.Fatalf("データ検査に失敗: %v", err)
	}
	var c struct {
		Result struct {
			Rows int `json:"rows"`
		} `json:"result"`
	}
	if err := json.Unmarshal(raw, &c); err != nil || c.Result.Rows != 4 {
		t.Fatalf("データ検査の行数が 4 ではない: %s (%v)", raw, err)
	}

	out := filepath.Join(dir, "judge")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "dim": 64, "ngram_max": 2, "epochs": 3, "seed": 0})
	if _, err := runTrainer(context.Background(), "judgment_train", train); err != nil {
		t.Fatalf("判断の学習に失敗: %v", err)
	}
	rep, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	raw, err = runTrainer(context.Background(), "judgment_report", rep)
	if err != nil {
		t.Fatalf("判断の詳細に失敗: %v", err)
	}
	var r struct {
		Rows     int                        `json:"rows"`
		Labels   map[string]json.RawMessage `json:"labels"`
		Accuracy float64                    `json:"accuracy"`
	}
	if err := json.Unmarshal(raw, &r); err != nil || r.Rows != 4 || len(r.Labels) < 2 {
		t.Fatalf("判断の詳細の形が違う: %s (%v)", raw, err)
	}

	corpus := filepath.Join(dir, "corpus.txt")
	if err := os.WriteFile(corpus, []byte("the quick brown fox jumps over the lazy dog. "), 0o644); err != nil {
		t.Fatal(err)
	}
	ng := filepath.Join(dir, "ngram")
	ngTrain, _ := json.Marshal(map[string]any{"dataset": corpus, "out_dir": ng, "order": 3})
	if _, err := runTrainer(context.Background(), "ngram_train", ngTrain); err != nil {
		t.Fatalf("n-gram の学習に失敗: %v", err)
	}
	tbl, _ := json.Marshal(map[string]any{"dataset": corpus, "model_dirs": []string{ng}})
	raw, err = runTrainer(context.Background(), "eval_table", tbl)
	if err != nil {
		t.Fatalf("評価の表に失敗: %v", err)
	}
	var tb struct {
		Best string `json:"best"`
	}
	if err := json.Unmarshal(raw, &tb); err != nil || tb.Best != ng {
		t.Fatalf("評価の表の最良が違う: %s (%v)", raw, err)
	}
}
