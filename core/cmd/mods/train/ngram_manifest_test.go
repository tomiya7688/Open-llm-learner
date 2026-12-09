package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestNgramManifestOverGo":"Go の入口から n-gram の成果物の manifest を書き、照合（runtime の前検査）が通ることを確かめる"},
//
//	"処理":["ngram_train で成果物を作る","export_manifest で manifest.json を書き、ファイルの sha256 に ngram.json が入ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物と manifest.json を書く",
//	"エラー":"学習・書き出しの失敗、または ngram.json の記録が無い場合はテストを失敗させる"}
func TestNgramManifestOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("abcabcabcabc"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "order": 3})
	if _, err := runTrainer(context.Background(), "ngram_train", train); err != nil {
		t.Fatalf("ngram_train: %v", err)
	}
	man := filepath.Join(out, "manifest.json")
	req, _ := json.Marshal(map[string]any{"model_dir": out, "out_path": man})
	if _, err := runTrainer(context.Background(), "export_manifest", req); err != nil {
		t.Fatalf("export_manifest: %v", err)
	}
	raw, err := os.ReadFile(man)
	if err != nil {
		t.Fatal(err)
	}
	var doc struct {
		Arch  string `json:"arch"`
		Files map[string]struct {
			Sha256 string `json:"sha256"`
		} `json:"files"`
	}
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatal(err)
	}
	if doc.Arch != "open-llm-learner.ngram" {
		t.Fatalf("manifest の構造名が n-gram ではありません: %q", doc.Arch)
	}
	if doc.Files["ngram.json"].Sha256 == "" {
		t.Fatalf("ngram.json の sha256 が記録されていません: %s", raw)
	}
}
