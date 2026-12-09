package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestVitFeaturesRejectsBadInputsOverGo":"vit_features の op に不正な要求を渡すと、Go の入口でエラーになることを確かめる（U184）"},
//
//	"処理":["存在しない model_dir と空の画素を送る","どちらもエラーになることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに場所を指すだけで、書かない"}}
func TestVitFeaturesRejectsBadInputsOverGo(t *testing.T) {
	missing := filepath.Join(t.TempDir(), "none")
	cases := []map[string]any{
		{"model_dir": missing, "pixels": [][]int{{1, 2}, {3, 4}}},
		{"model_dir": missing, "pixels": []int{}},
	}
	for _, c := range cases {
		req, _ := json.Marshal(c)
		if _, err := runTrainer(context.Background(), "vit_features", req); err == nil {
			t.Fatalf("vit_features の不正な要求が拒否されていません: %s", req)
		}
	}
}
