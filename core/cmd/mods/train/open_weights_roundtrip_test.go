package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestOpenWeightsRefusalsOverGo":"Go の入口から import_open_weights を呼び、知らない語彙の扱い・重みの無いフォルダ・範囲外の語彙を拒否することを確かめる"},
//
//	"処理":["重みの無い HF フォルダで取り込みを呼び、拒否されることを見る","不明な tokenizer を指定し、拒否されることを見る","範囲外の語彙（1）を ids で指定し、拒否されることを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに HF の設定だけを書く（テスト終了時に消える）",
//	"エラー":"拒否されるべき入力が通った時、またはエラーの内容が期待と違う時は失敗させる"}
func TestOpenWeightsRefusalsOverGo(t *testing.T) {
	dir := t.TempDir()
	hf := filepath.Join(dir, "hf")
	if err := os.MkdirAll(hf, 0o755); err != nil {
		t.Fatal(err)
	}
	cfg := map[string]any{"model_type": "llama", "hidden_size": 16, "num_attention_heads": 2,
		"num_hidden_layers": 1, "intermediate_size": 64, "vocab_size": 300, "num_key_value_heads": 2}
	b, _ := json.Marshal(cfg)
	if err := os.WriteFile(filepath.Join(hf, "config.json"), b, 0o644); err != nil {
		t.Fatal(err)
	}

	// 重みが無いフォルダは拒否する
	req, _ := json.Marshal(map[string]any{"hf_dir": hf, "out_dir": filepath.Join(dir, "o1"), "tokenizer": "ids"})
	if _, err := runTrainer(context.Background(), "import_open_weights", req); err == nil ||
		!strings.Contains(err.Error(), "model.safetensors") {
		t.Fatalf("重みの無いフォルダが拒否されません: %v", err)
	}

	// 知らない tokenizer は拒否する
	req, _ = json.Marshal(map[string]any{"hf_dir": hf, "out_dir": filepath.Join(dir, "o2"), "tokenizer": "sentencepiece"})
	if _, err := runTrainer(context.Background(), "import_open_weights", req); err == nil ||
		!strings.Contains(err.Error(), "tokenizer") {
		t.Fatalf("不明な tokenizer が拒否されません: %v", err)
	}

	// ids で語彙が範囲外（1）の時は拒否する
	cfg["vocab_size"] = 1
	b, _ = json.Marshal(cfg)
	if err := os.WriteFile(filepath.Join(hf, "config.json"), b, 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ = json.Marshal(map[string]any{"hf_dir": hf, "out_dir": filepath.Join(dir, "o3"), "tokenizer": "ids"})
	if _, err := runTrainer(context.Background(), "import_open_weights", req); err == nil ||
		!strings.Contains(err.Error(), "語彙") {
		t.Fatalf("範囲外の語彙が拒否されません: %v", err)
	}
}
