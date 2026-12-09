package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestJudgmentRoundTripOverGo":"Go の入口から判断（文→ラベル）の学習・予測・評価を通し、判断 Task が結ばれた成果物ができることを確かめる"},
//
//	"処理":["ラベル<TAB>文 のデータを作る","judgment_train で学習し、成果物に判断 Task が書かれることを確かめる","judgment_predict で既知の文のラベルを得る","judgment_evaluate で正解率と行数を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、Task が無い、予測が正解でなければ失敗させる"}
func TestJudgmentRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "rows.tsv")
	rows := "order\t注文したい\norder\t商品を買いたい\nhelp\t使い方を教えて\nhelp\t操作が分からない\n"
	if err := os.WriteFile(data, []byte(rows), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "judge")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "dim": 256, "epochs": 5})
	res, err := runTrainer(context.Background(), "judgment_train", train)
	if err != nil {
		t.Fatalf("judgment_train: %v", err)
	}
	if _, err := os.Stat(filepath.Join(out, "task.json")); err != nil {
		t.Fatalf("判断 Task（task.json）が書かれていません: %v (%s)", err, res)
	}
	pred, _ := json.Marshal(map[string]any{"model_dir": out, "text": "使い方を教えて"})
	res, err = runTrainer(context.Background(), "judgment_predict", pred)
	if err != nil {
		t.Fatalf("judgment_predict: %v", err)
	}
	var p struct {
		Label string `json:"label"`
	}
	if err := json.Unmarshal(res, &p); err != nil || p.Label != "help" {
		t.Fatalf("予測が正解の help になりません: %v %s", err, res)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err = runTrainer(context.Background(), "judgment_evaluate", ev)
	if err != nil {
		t.Fatalf("judgment_evaluate: %v", err)
	}
	var e struct {
		Rows int `json:"rows"`
	}
	if err := json.Unmarshal(res, &e); err != nil || e.Rows != 4 {
		t.Fatalf("評価の行数が違います: %v %s", err, res)
	}
}
