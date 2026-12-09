package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestCRFRoundTripOverGo":"Go の入口から CRF の学習・予測・評価を通し、文字ごとのラベルが正しく返ることを確かめる"},
//
//	"処理":["文字<TAB>ラベルの列（文の区切りは空行）のデータを作る","crf_train で学習する","crf_predict で既知の文字列のラベルを得る","crf_evaluate で正解率と文字数を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、ラベルが期待と違えば失敗させる"}
func TestCRFRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.tsv")
	var b strings.Builder
	for i := 0; i < 20; i++ {
		b.WriteString("a\tB\nb\tI\n\n")
		b.WriteString("c\tO\nd\tO\n\n")
	}
	if err := os.WriteFile(data, []byte(b.String()), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "crf")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "epochs": 5, "lr": 0.2})
	if _, err := runTrainer(context.Background(), "crf_train", train); err != nil {
		t.Fatalf("crf_train: %v", err)
	}
	pred, _ := json.Marshal(map[string]any{"model_dir": out, "text": "ab"})
	res, err := runTrainer(context.Background(), "crf_predict", pred)
	if err != nil {
		t.Fatalf("crf_predict: %v", err)
	}
	var p struct {
		Labels []string `json:"labels"`
	}
	if err := json.Unmarshal(res, &p); err != nil || len(p.Labels) != 2 || p.Labels[0] != "B" || p.Labels[1] != "I" {
		t.Fatalf("予測が B I になりません: %v %s", err, res)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err = runTrainer(context.Background(), "crf_evaluate", ev)
	if err != nil {
		t.Fatalf("crf_evaluate: %v", err)
	}
	var e struct {
		Chars int `json:"chars"`
	}
	if err := json.Unmarshal(res, &e); err != nil || e.Chars != 80 {
		t.Fatalf("文字数が期待（80）と違います: %v %s", err, res)
	}
}
