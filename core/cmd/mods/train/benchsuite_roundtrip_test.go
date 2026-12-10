package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestBenchmarkSuiteRejectsBadThresholdsOverGo":"Go の入口から benchmark_suite を呼び、未知の閾値が拒否されることを確かめる"},
//
//	"処理":["存在しないモデルと未知の閾値を渡す","拒否されることを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（通ったら t.Fatalf）",
//	"副作用":"なし",
//	"エラー":"拒否されるべき入力が通ったら失敗させる"}
func TestBenchmarkSuiteRejectsBadThresholdsOverGo(t *testing.T) {
	req, _ := json.Marshal(map[string]any{
		"model_dir":  t.TempDir() + "/none",
		"dataset":    "x.txt",
		"prompts":    []string{"a"},
		"thresholds": map[string]any{"unknown_key": 1},
	})
	if _, err := runTrainer(context.Background(), "benchmark_suite", req); err == nil {
		t.Fatalf("未知の閾値が拒否されませんでした")
	}
}
