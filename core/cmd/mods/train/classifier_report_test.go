package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestTextCnnAndHybridReportOverGo":"Go の入口から CNN と Hybrid の学習と報告（report）が動き、正解率と指標が返ることを確かめる"},
//
//	"処理":["二つのラベルの TSV で text_cnn_train と hybrid_train を実行する","同じデータで text_cnn_report と hybrid_report を実行し、accuracy と labels が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・報告の失敗、または accuracy か labels が無い場合はテストを失敗させる"}
func TestTextCnnAndHybridReportOverGo(t *testing.T) {
	requireTorch(t)
	dir := t.TempDir()
	data := filepath.Join(dir, "data.tsv")
	rows := "sports\tthe team won the match\nfood\tbake the bread with salt\nsports\tthe player scored a goal\nfood\tcook the soup and rice\n"
	if err := os.WriteFile(data, []byte(rows), 0o644); err != nil {
		t.Fatal(err)
	}
	cases := []struct {
		train, report string
		params        map[string]any
	}{
		{"text_cnn_train", "text_cnn_report", map[string]any{"emb": 8, "filters": 8, "widths": []int{2, 3}, "epochs": 5, "lr": 0.02}},
		{"hybrid_train", "hybrid_report", map[string]any{"emb": 8, "filters": 8, "hidden": 8, "epochs": 5, "lr": 0.02}},
	}
	for _, c := range cases {
		out := filepath.Join(dir, c.train)
		req := map[string]any{"dataset": data, "out_dir": out}
		for k, v := range c.params {
			req[k] = v
		}
		body, _ := json.Marshal(req)
		if _, err := runTrainer(context.Background(), c.train, body); err != nil {
			t.Fatalf("%s: %v", c.train, err)
		}
		rep, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
		res, err := runTrainer(context.Background(), c.report, rep)
		if err != nil {
			t.Fatalf("%s: %v", c.report, err)
		}
		var got map[string]any
		if err := json.Unmarshal(res, &got); err != nil {
			t.Fatal(err)
		}
		if _, ok := got["accuracy"]; !ok {
			t.Fatalf("%s: accuracy が返っていません: %s", c.report, res)
		}
		if _, ok := got["labels"]; !ok {
			t.Fatalf("%s: labels が返っていません: %s", c.report, res)
		}
	}
}
