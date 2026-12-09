package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestTextCnnLabelRejectsBadInputsOverGo":"text_cnn_label の op に不正な要求を渡すと、Go の入口でエラーになることを確かめる（U190）"},
//
//	"処理":["ラベルが 1 種類のデータの学習と、存在しない成果物の予測・評価を送る","どれもエラーになることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに場所を指すだけで、書かない"}}
func TestTextCnnLabelRejectsBadInputsOverGo(t *testing.T) {
	missing := filepath.Join(t.TempDir(), "none")
	cases := []struct {
		op  string
		req map[string]any
	}{
		{"text_cnn_label_train", map[string]any{"dataset": filepath.Join(missing, "no.txt"), "out_dir": missing}},
		{"text_cnn_label_predict", map[string]any{"model_dir": missing, "text": "a"}},
		{"text_cnn_label_evaluate", map[string]any{"model_dir": missing, "dataset": filepath.Join(missing, "no.txt")}},
	}
	for _, c := range cases {
		req, _ := json.Marshal(c.req)
		if _, err := runTrainer(context.Background(), c.op, req); err == nil {
			t.Fatalf("%s の不正な要求が拒否されていません: %s", c.op, req)
		}
	}
}
