package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestJudgmentReportMatchesEvaluateOverGo":"Go の入口から判断のレポートと評価を同じデータで呼び、正解率と行数が一致することを確かめる"},
//
//	"処理":["ラベル<TAB>文のデータで judgment_train する","judgment_evaluate の正解率と行数を得る","judgment_report の正解率と行数を得て、評価と一致することを確かめる","レポートのラベル別の指標が両方のラベルを含むことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、正解率・行数・ラベルの指標が一致しなければ失敗させる"}
func TestJudgmentReportMatchesEvaluateOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "rows.tsv")
	rows := "order\t注文したい\norder\t商品を買いたい\nhelp\t使い方を教えて\nhelp\t操作が分からない\n"
	if err := os.WriteFile(data, []byte(rows), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "judge")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "dim": 256, "epochs": 5})
	if _, err := runTrainer(context.Background(), "judgment_train", train); err != nil {
		t.Fatalf("judgment_train: %v", err)
	}
	req, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	evRes, err := runTrainer(context.Background(), "judgment_evaluate", req)
	if err != nil {
		t.Fatalf("judgment_evaluate: %v", err)
	}
	var ev struct {
		Accuracy float64 `json:"accuracy"`
		Rows     int     `json:"rows"`
	}
	if err := json.Unmarshal(evRes, &ev); err != nil {
		t.Fatalf("評価の読込み: %v %s", err, evRes)
	}
	repRes, err := runTrainer(context.Background(), "judgment_report", req)
	if err != nil {
		t.Fatalf("judgment_report: %v", err)
	}
	var rep struct {
		Accuracy float64                   `json:"accuracy"`
		Rows     int                       `json:"rows"`
		Labels   map[string]map[string]any `json:"labels"`
	}
	if err := json.Unmarshal(repRes, &rep); err != nil {
		t.Fatalf("レポートの読込み: %v %s", err, repRes)
	}
	if rep.Accuracy != ev.Accuracy || rep.Rows != ev.Rows || rep.Rows != 4 {
		t.Fatalf("レポートと評価が一致しません: 評価=%+v レポート=%+v", ev, rep.Accuracy)
	}
	if _, ok := rep.Labels["order"]; !ok {
		t.Fatalf("ラベル order の指標がありません: %s", repRes)
	}
	if _, ok := rep.Labels["help"]; !ok {
		t.Fatalf("ラベル help の指標がありません: %s", repRes)
	}
}
