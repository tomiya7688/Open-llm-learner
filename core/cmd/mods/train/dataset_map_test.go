package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestDatasetMapOverGo":"dataset_map を Go の入口から呼び、列の移しと Contract の検査が返ることを確かめる"},
//
//	"処理":["元の JSONL を一時フォルダに書く","dataset_map を runTrainer で呼ぶ","mapped と check.valid を確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに JSONL を書く",
//	"エラー":"呼出しが失敗した場合、または移せた行数が違う場合はテストを失敗させる"}
func TestDatasetMapOverGo(t *testing.T) {
	dir := t.TempDir()
	src := filepath.Join(dir, "src.jsonl")
	if err := os.WriteFile(src, []byte("{\"sentence\":\"good\",\"category\":\"pos\"}\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ := json.Marshal(map[string]any{
		"dataset":  src,
		"out_path": filepath.Join(dir, "out.jsonl"),
		"mapping":  map[string]string{"sentence": "inputs.text", "category": "targets.label"},
		"contract": map[string]any{
			"inputs":  map[string]any{"text": map[string]any{"type": "string"}},
			"targets": map[string]any{"label": map[string]any{"type": "string"}},
		},
	})
	res, err := runTrainer(context.Background(), "dataset_map", req)
	if err != nil {
		t.Fatalf("dataset_map: %v", err)
	}
	var got struct {
		Mapped int `json:"mapped"`
		Check  struct {
			Valid int `json:"valid"`
		} `json:"check"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.Mapped != 1 || got.Check.Valid != 1 {
		t.Fatalf("結果が想定と違います: %s", res)
	}
}
