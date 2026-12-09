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
