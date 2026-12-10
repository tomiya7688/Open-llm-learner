package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestBenchAndAgreementRejectBadInputOverGo":"Go の入口から bench_table と generation_agreement を呼び、不正な入力が結果を返さず拒否されることを確かめる"},
//
//	"処理":["モデルの無いフォルダを渡して bench_table が失敗することを見る","期待の続きの数が文頭と違う時に generation_agreement が失敗することを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（期待と違う時は t.Fatalf）",
//	"副作用":"なし（一時ディレクトリも書かない）",
//	"エラー":"拒否されるべき入力が通ったら失敗させる"}
func TestBenchAndAgreementRejectBadInputOverGo(t *testing.T) {
	missing, _ := json.Marshal(map[string]any{"model_dir": t.TempDir() + "/none", "dataset": "x.txt"})
	if _, err := runTrainer(context.Background(), "bench_table", missing); err == nil {
		t.Fatalf("存在しないモデルの bench_table が拒否されませんでした")
	}
	// 文頭 2 件に対して期待の続きが 1 件だけなので、拒否されるべき。
	mismatch, _ := json.Marshal(map[string]any{
		"model_dir": t.TempDir() + "/none",
		"prompts":   []string{"a", "b"},
		"expected":  []string{"x"},
	})
	if _, err := runTrainer(context.Background(), "generation_agreement", mismatch); err == nil {
		t.Fatalf("文頭と期待の数が違う generation_agreement が拒否されませんでした")
	}
}
