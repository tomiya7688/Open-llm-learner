package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestEntryRejectsBadInputsOverGo":"Go の入口から、Dataset Mapping の宛先の誤りと、外部の接続先の要求が拒否されることを確かめる"},
//
//	"処理":["宛先の誤りを含む dataset_map の要求を runTrainer で呼ぶ","外部のホストを指す openai_compat_generate を呼ぶ","どちらもエラーになり、成果物を書かないことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに入力を書く",
//	"エラー":"成功した場合、または出力ファイルが書かれた場合はテストを失敗させる"}
func TestEntryRejectsBadInputsOverGo(t *testing.T) {
	dir := t.TempDir()
	src := filepath.Join(dir, "src.jsonl")
	if err := os.WriteFile(src, []byte("{\"sentence\":\"good\"}\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "out.jsonl")
	bad, _ := json.Marshal(map[string]any{
		"dataset":  src,
		"out_path": out,
		"mapping":  map[string]string{"sentence": "features.text"},
		"contract": map[string]any{"inputs": map[string]any{"text": map[string]any{"type": "string"}}},
	})
	if _, err := runTrainer(context.Background(), "dataset_map", bad); err == nil {
		t.Fatal("宛先の誤りが拒否されていません")
	}
	if _, statErr := os.Stat(out); statErr == nil {
		t.Fatal("拒否された要求で出力が書かれました")
	}

	ext, _ := json.Marshal(map[string]any{"base_url": "http://example.com", "model": "m", "prompt": "x"})
	if _, err := runTrainer(context.Background(), "openai_compat_generate", ext); err == nil {
		t.Fatal("外部の接続先が拒否されていません")
	}
}
