package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestJudgmentEvaluateOverGo":"判断の評価（judgment_evaluate）を Go の入口から行い、正解率と行数が返ることを確かめる"},
//
//	"処理":["ラベル付きデータを一時フォルダに書く","linear_train で学習し、judgment_evaluate を runTrainer で呼ぶ","accuracy と rows が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・評価が失敗した場合、または rows が学習データの行数と一致しない場合はテストを失敗させる"}
func TestJudgmentEvaluateOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.tsv")
	body := "pos\tgood movie\nneg\tbad movie\npos\tgreat fun\nneg\tawful boring\n"
	if err := os.WriteFile(data, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "epochs": 3})
	if _, err := runTrainer(context.Background(), "linear_train", train); err != nil {
		t.Fatalf("linear_train: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "judgment_evaluate", ev)
	if err != nil {
		t.Fatalf("judgment_evaluate: %v", err)
	}
	var got struct {
		Accuracy float64 `json:"accuracy"`
		Rows     int     `json:"rows"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.Rows != 4 || got.Accuracy < 0 || got.Accuracy > 1 {
		t.Fatalf("結果が想定と違います: %s", res)
	}
}
