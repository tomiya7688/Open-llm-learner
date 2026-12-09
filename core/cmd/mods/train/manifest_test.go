package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestExportManifestWritesFile":"学習した成果物から manifest.json を書き、形式名と版と構造が入ることを確かめる"},
//
//	"処理":["小さな GRU を学習する","export_manifest で一覧を書く","形式名・版・構造を読んで確かめる"],
//	"引数":{"t":"Go の試験の管理者"},"戻り値":{},"副作用":{"ファイル":"一時フォルダに学習の成果物と一覧を書く"}}
func TestExportManifestWritesFile(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "gru")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "arch": "gru",
		"d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("gru の学習に失敗: %v", err)
	}
	out := filepath.Join(t.TempDir(), "manifest.json")
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "out_path": out})
	if _, err := runTrainer(context.Background(), "export_manifest", req); err != nil {
		t.Fatalf("manifest の書き出しに失敗: %v", err)
	}
	raw, err := os.ReadFile(out)
	if err != nil {
		t.Fatal(err)
	}
	var doc struct {
		Format        string `json:"format"`
		FormatVersion string `json:"format_version"`
		Arch          string `json:"arch"`
	}
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatalf("manifest が JSON として読めない: %v", err)
	}
	if doc.Format != "open-llm-learner.manifest" || doc.FormatVersion != "1" || doc.Arch != "gru" {
		t.Fatalf("manifest の形式・版・構造が正しくない: %+v", doc)
	}
}

// {"責務":{"TestRuntimeDeterminismAndBatchOverGo":"Go の入口から決定性の検証とバッチ生成が動き、結果が一致することを確かめる"},
//
//	"処理":["小さな GRU を学習して manifest を書く","runtime_determinism で同じ入力の一致を見る","runtime_generate_batch で件数分の結果を見る"],
//	"引数":{"t":"Go の試験の管理者"},"戻り値":{},"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
func TestRuntimeDeterminismAndBatchOverGo(t *testing.T) {
	requireTorch(t)
	dir := filepath.Join(t.TempDir(), "gru")
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": dir, "arch": "gru",
		"d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("gru の学習に失敗: %v", err)
	}
	man, _ := json.Marshal(map[string]any{"model_dir": dir, "out_path": filepath.Join(dir, "manifest.json")})
	if _, err := runTrainer(context.Background(), "export_manifest", man); err != nil {
		t.Fatalf("manifest の書き出しに失敗: %v", err)
	}
	det, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the ", "max_new_tokens": 6,
		"temperature": 0.8, "seed": 3, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "runtime_determinism", det)
	if err != nil {
		t.Fatalf("決定性の検証に失敗: %v", err)
	}
	var d struct {
		Same bool `json:"same"`
	}
	if err := json.Unmarshal(raw, &d); err != nil || !d.Same {
		t.Fatalf("同じ入力の生成が一致しない: %s (%v)", raw, err)
	}
	batch, _ := json.Marshal(map[string]any{"model_dir": dir, "prompts": []string{"the ", "fox "},
		"max_new_tokens": 4, "temperature": 0, "device": "cpu"})
	raw, err = runTrainer(context.Background(), "runtime_generate_batch", batch)
	if err != nil {
		t.Fatalf("バッチ生成に失敗: %v", err)
	}
	var b struct {
		Results []struct {
			Text string `json:"text"`
		} `json:"results"`
	}
	if err := json.Unmarshal(raw, &b); err != nil || len(b.Results) != 2 {
		t.Fatalf("バッチの結果が 2 件ではない: %s (%v)", raw, err)
	}
	stream, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the ", "max_new_tokens": 6,
		"temperature": 0, "device": "cpu"})
	sraw, err := runTrainer(context.Background(), "runtime_generate_stream", stream)
	if err != nil {
		t.Fatalf("逐次生成に失敗: %v", err)
	}
	var st struct {
		Text      string `json:"text"`
		NewTokens int    `json:"new_tokens"`
	}
	if err := json.Unmarshal(sraw, &st); err != nil || st.NewTokens != 6 {
		t.Fatalf("逐次生成の結果が正しくない: %s (%v)", sraw, err)
	}
}
