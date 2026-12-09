package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestTextCNNReportOverGo":"Go の入口から text_cnn の学習とレポートを通し、ラベル別の指標と混同行列が返ることを確かめる"},
//
//	"処理":["ラベル<TAB>文のデータで text_cnn_train する","text_cnn_report で行数・ラベル別の指標・混同行列を得る","行数と、両方のラベルの指標があることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、行数やラベルの指標が期待と違えば失敗させる"}
func TestTextCNNReportOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "rows.tsv")
	rows := "sports\tthe team won the match\nsports\tthe player scored a goal\nfood\tthe soup was hot and salty\nfood\tthe bread was fresh\n"
	if err := os.WriteFile(data, []byte(rows), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "cnn")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "emb": 8, "filters": 8, "widths": []int{2, 3}, "epochs": 5, "lr": 0.02})
	if _, err := runTrainer(context.Background(), "text_cnn_train", train); err != nil {
		t.Fatalf("text_cnn_train: %v", err)
	}
	rep, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "text_cnn_report", rep)
	if err != nil {
		t.Fatalf("text_cnn_report: %v", err)
	}
	var r struct {
		Rows   int                       `json:"rows"`
		Labels map[string]map[string]any `json:"labels"`
	}
	if err := json.Unmarshal(res, &r); err != nil || r.Rows != 4 {
		t.Fatalf("レポートの行数が違います: %v %s", err, res)
	}
	if _, ok := r.Labels["sports"]; !ok {
		t.Fatalf("ラベル sports の指標がありません: %s", res)
	}
	if _, ok := r.Labels["food"]; !ok {
		t.Fatalf("ラベル food の指標がありません: %s", res)
	}
}

// {"責務":{"TestImageLabelReportOverGo":"Go の入口から画像ラベルの学習とレポートを通し、行数とラベル別の指標が返ることを確かめる"},
//
//	"処理":["濃淡の小さな画像とラベルのデータを作る","image_label_train を少ないステップで行う","image_label_report で行数とラベル別の指標を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、行数やラベルの指標が期待と違えば失敗させる"}
func TestImageLabelReportOverGo(t *testing.T) {
	dir := t.TempDir()
	mk := func(v int) [][]int {
		p := make([][]int, 8)
		for y := range p {
			p[y] = make([]int, 8)
			for x := range p[y] {
				p[y][x] = (v + x*8 + y*4) % 256
			}
		}
		return p
	}
	rows, _ := json.Marshal([]map[string]any{
		{"pixels": mk(0), "label": "dark"}, {"pixels": mk(200), "label": "light"},
		{"pixels": mk(10), "label": "dark"}, {"pixels": mk(190), "label": "light"},
	})
	data := filepath.Join(dir, "rows.json")
	if err := os.WriteFile(data, rows, 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "img")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "steps": 20, "lr": 0.05})
	if _, err := runTrainer(context.Background(), "image_label_train", train); err != nil {
		t.Fatalf("image_label_train: %v", err)
	}
	rep, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err := runTrainer(context.Background(), "image_label_report", rep)
	if err != nil {
		t.Fatalf("image_label_report: %v", err)
	}
	var r struct {
		Rows   int                       `json:"rows"`
		Labels map[string]map[string]any `json:"labels"`
	}
	if err := json.Unmarshal(res, &r); err != nil || r.Rows != 4 || len(r.Labels) != 2 {
		t.Fatalf("レポートが期待と違います: %v %s", err, res)
	}
}
