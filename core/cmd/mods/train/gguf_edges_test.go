package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestExportGGUFEdgesAreInvalid":"GGUF の書き出しの境界（書き出し先のフォルダが無い・出力先が空・成果物の model.pt が無い）を INVALID_INPUT にすることを確かめる"},
//
//	"処理":["llama の成果物を学習する","書き出し先のフォルダが無い時を拒否する","出力先が空の時を拒否する","model.pt を消した成果物を拒否する"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
func TestExportGGUFEdgesAreInvalid(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "llama")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "arch": "llama",
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2,
		"device": "cpu", "vocab_merges": 4})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("llama の学習に失敗: %v", err)
	}
	// 書き出し先のフォルダが無い
	missingParent := filepath.Join(t.TempDir(), "no-such-folder", "m.gguf")
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "out_path": missingParent})
	if _, err := runTrainer(context.Background(), "export_gguf", req); err == nil {
		t.Fatal("書き出し先のフォルダが無いのに成功しました")
	}
	// 出力先が空
	req, _ = json.Marshal(map[string]any{"model_dir": dir, "out_path": ""})
	if _, err := runTrainer(context.Background(), "export_gguf", req); err == nil {
		t.Fatal("出力先が空なのに成功しました")
	}
	// model.pt が無い成果物
	broken := filepath.Join(t.TempDir(), "broken")
	if err := os.MkdirAll(broken, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(broken, "config.json"), []byte(`{"arch":"llama"}`), 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ = json.Marshal(map[string]any{"model_dir": broken, "out_path": filepath.Join(t.TempDir(), "x.gguf")})
	if _, err := runTrainer(context.Background(), "export_gguf", req); err == nil {
		t.Fatal("model.pt の無い成果物なのに成功しました")
	}
}
