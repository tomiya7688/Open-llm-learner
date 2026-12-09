package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestExportGGUFWritesFile":"llama の成果物を GGUF に書くと、先頭が GGUF の版 3 の一つのファイルになることを確かめる"}}
func TestExportGGUFWritesFile(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "llama")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "arch": "llama",
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2,
		"device": "cpu", "vocab_merges": 4})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("llama の学習に失敗: %v", err)
	}
	out := filepath.Join(t.TempDir(), "model.gguf")
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "out_path": out})
	if _, err := runTrainer(context.Background(), "export_gguf", req); err != nil {
		t.Fatalf("GGUF の書き出しに失敗: %v", err)
	}
	raw, err := os.ReadFile(out)
	if err != nil {
		t.Fatal(err)
	}
	if len(raw) < 8 || string(raw[:4]) != "GGUF" || raw[4] != 3 {
		t.Fatalf("GGUF の先頭が正しくない: %q", raw[:8])
	}
}

// {"責務":{"TestExportGGUFMissingModelIsInvalid":"成果物の無いフォルダから GGUF を書こうとすると INVALID_INPUT になることを確かめる"}}
func TestExportGGUFMissingModelIsInvalid(t *testing.T) {
	requireTorch(t)
	req, _ := json.Marshal(map[string]any{"model_dir": t.TempDir(), "out_path": filepath.Join(t.TempDir(), "x.gguf")})
	_, err := runTrainer(context.Background(), "export_gguf", req)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("成果物が無いのに INVALID_INPUT にならない: %v", err)
	}
}

// {"責務":{"TestExportGGUFRejectsOtherArch":"llama 以外の構造の成果物は、GGUF の書き出しで INVALID_INPUT になることを確かめる（llama.cpp が読めるのは llama の構造だけ）"}}
func TestExportGGUFRejectsOtherArch(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 4)
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "out_path": filepath.Join(t.TempDir(), "x.gguf")})
	_, err := runTrainer(context.Background(), "export_gguf", req)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("transformer の GGUF が INVALID_INPUT にならない: %v", err)
	}
}
