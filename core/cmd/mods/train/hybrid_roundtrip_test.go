package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestHybridRoundTripOverGo":"Go の入口から hybrid（CNN→GRU）の学習・予測・評価を通し、学習した文の予測が正解になることを確かめる"},
//
//	"処理":["ラベル<TAB>文のデータを作る","hybrid_train で学習する","hybrid_predict で学習した文のラベルを得る","hybrid_evaluate で正解率と行数を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、予測が正解でなければ失敗させる"}
func TestHybridRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "rows.tsv")
	var b strings.Builder
	for i := 0; i < 6; i++ {
		b.WriteString("sports\tthe team won the match\n")
		b.WriteString("food\tfresh bread and warm soup\n")
	}
	if err := os.WriteFile(data, []byte(b.String()), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "hybrid")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "emb": 8, "filters": 8, "hidden": 8, "epochs": 20, "lr": 0.02})
	if _, err := runTrainer(context.Background(), "hybrid_train", train); err != nil {
		t.Fatalf("hybrid_train: %v", err)
	}
	pred, _ := json.Marshal(map[string]any{"model_dir": out, "text": "fresh bread and warm soup"})
	res, err := runTrainer(context.Background(), "hybrid_predict", pred)
	if err != nil {
		t.Fatalf("hybrid_predict: %v", err)
	}
	var p struct {
		Label string `json:"label"`
	}
	if err := json.Unmarshal(res, &p); err != nil || p.Label != "food" {
		t.Fatalf("予測が food になりません: %v %s", err, res)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err = runTrainer(context.Background(), "hybrid_evaluate", ev)
	if err != nil {
		t.Fatalf("hybrid_evaluate: %v", err)
	}
	var e struct {
		Rows int `json:"rows"`
	}
	if err := json.Unmarshal(res, &e); err != nil || e.Rows != 12 {
		t.Fatalf("評価の行数が期待（12）と違います: %v %s", err, res)
	}
}
