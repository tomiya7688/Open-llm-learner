package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestTaskCheckRejectsImageOnTextRuntimeOverGo":"画像入力の Task を文章の Runtime に結ぶと、Go の入口から INVALID_INPUT になることを確かめる"},
//
//	"処理":["画像入力・文章出力の Task を linear-text の Runtime に結ぶ要求を作る","task_check を runTrainer で呼ぶ","矛盾として拒否されることを確かめる","文章入力・ラベル出力は通ることも確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{}}
func TestTaskCheckRejectsImageOnTextRuntimeOverGo(t *testing.T) {
	bad, _ := json.Marshal(map[string]any{
		"task":    map[string]any{"input": "image", "output": "text"},
		"runtime": "linear-text",
	})
	if _, err := runTrainer(context.Background(), "task_check", bad); err == nil {
		t.Fatal("画像入力を文章の Runtime に結んだのに拒否されませんでした")
	}
	good, _ := json.Marshal(map[string]any{
		"task":    map[string]any{"input": "text", "output": "label"},
		"runtime": "linear-text",
	})
	if _, err := runTrainer(context.Background(), "task_check", good); err != nil {
		t.Fatalf("文章→ラベルは通るはずです: %v", err)
	}
}
