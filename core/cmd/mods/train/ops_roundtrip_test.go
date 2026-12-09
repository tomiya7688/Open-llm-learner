package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestRankerRoundTripOverGo":"Go の入口から ranker の学習・評価・順位付けを通し、正解の候補が上位に来る成果物ができることを確かめる"},
//
//	"処理":["問いごとに正解と不正解の候補を書いたデータを作る","ranker_train で学習する","ranker_evaluate で上位 1 件の正解率を得る","ranker_rank で順位付けし、正解の候補が先頭になることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、または正解が先頭にならなければ失敗させる"}
func TestRankerRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "pairs.tsv")
	// 形式: 問い<TAB>候補<TAB>正解（1）か不正解（0）
	rows := "猫が好き\t猫の話\t1\n猫が好き\t株価の話\t0\n株価を知りたい\t株価の話\t1\n株価を知りたい\t猫の話\t0\n"
	if err := os.WriteFile(data, []byte(rows), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "ranker")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "epochs": 30, "lr": 0.5})
	if _, err := runTrainer(context.Background(), "ranker_train", train); err != nil {
		t.Fatalf("ranker_train: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"dataset": data, "model_dir": out})
	res, err := runTrainer(context.Background(), "ranker_evaluate", ev)
	if err != nil {
		t.Fatalf("ranker_evaluate: %v", err)
	}
	var score struct {
		Queries int     `json:"queries"`
		Top1Acc float64 `json:"top1_accuracy"`
	}
	if err := json.Unmarshal(res, &score); err != nil {
		t.Fatalf("評価の読込み: %v", err)
	}
	if score.Queries != 2 || score.Top1Acc != 1.0 {
		t.Fatalf("評価が期待と違います: %s", res)
	}
	rk, _ := json.Marshal(map[string]any{"model_dir": out, "query": "猫が好き", "candidates": []string{"株価の話", "猫の話"}})
	res, err = runTrainer(context.Background(), "ranker_rank", rk)
	if err != nil {
		t.Fatalf("ranker_rank: %v", err)
	}
	var ranked struct {
		Ranked []struct {
			Text string `json:"text"`
		} `json:"ranked"`
	}
	if err := json.Unmarshal(res, &ranked); err != nil || len(ranked.Ranked) != 2 {
		t.Fatalf("順位付けの読込み: %v %s", err, res)
	}
	if ranked.Ranked[0].Text != "猫の話" {
		t.Fatalf("正解の候補が先頭になりません: %s", res)
	}
}

// {"責務":{"TestTextCNNRoundTripOverGo":"Go の入口から text_cnn の学習・予測・評価を通し、成果物が読めて確率が返ることを確かめる"},
//
//	"処理":["ラベルと文のデータを作る（ラベル<TAB>文）","text_cnn_train で学習する","text_cnn_predict で一文を予測し、確率が 0 から 1 の範囲か確かめる","text_cnn_evaluate で正解率と行数を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、確率が範囲外、行数が違えば失敗させる"}
func TestTextCNNRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "rows.tsv")
	rows := "greet\tこんにちは\ngreet\tおはよう\nthanks\tありがとう\nthanks\tどうもありがとう\n"
	if err := os.WriteFile(data, []byte(rows), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "cnn")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "epochs": 3})
	if _, err := runTrainer(context.Background(), "text_cnn_train", train); err != nil {
		t.Fatalf("text_cnn_train: %v", err)
	}
	pred, _ := json.Marshal(map[string]any{"model_dir": out, "text": "ありがとう"})
	res, err := runTrainer(context.Background(), "text_cnn_predict", pred)
	if err != nil {
		t.Fatalf("text_cnn_predict: %v", err)
	}
	var p struct {
		Label       string  `json:"label"`
		Probability float64 `json:"probability"`
	}
	if err := json.Unmarshal(res, &p); err != nil || p.Label == "" {
		t.Fatalf("予測の読込み: %v %s", err, res)
	}
	if p.Probability < 0 || p.Probability > 1 {
		t.Fatalf("確率が範囲外です: %v", p.Probability)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err = runTrainer(context.Background(), "text_cnn_evaluate", ev)
	if err != nil {
		t.Fatalf("text_cnn_evaluate: %v", err)
	}
	var e struct {
		Rows int `json:"rows"`
	}
	if err := json.Unmarshal(res, &e); err != nil || e.Rows != 4 {
		t.Fatalf("評価の行数が違います: %v %s", err, res)
	}
}
