package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestPreflightOverGo":"preflight を Go の入口から呼び、報告の ok と件数が返ることを確かめる"},
//
//	"処理":["正しいデータと誤りのあるデータを一時フォルダに書く","preflight を runTrainer で呼ぶ","ok と rows を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに書く"}}
func TestPreflightOverGo(t *testing.T) {
	dir := t.TempDir()
	good := filepath.Join(dir, "good.txt")
	bad := filepath.Join(dir, "bad.txt")
	if err := os.WriteFile(good, []byte("pos\tよい\nneg\t悪い\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(bad, []byte("no tab\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ := json.Marshal(map[string]any{"dataset": good})
	res, err := runTrainer(context.Background(), "preflight", req)
	if err != nil {
		t.Fatalf("preflight: %v", err)
	}
	var got struct {
		OK   bool `json:"ok"`
		Rows int  `json:"rows"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if !got.OK || got.Rows != 2 {
		t.Fatalf("報告が想定と違います: %s", res)
	}
	req, _ = json.Marshal(map[string]any{"dataset": bad})
	res, err = runTrainer(context.Background(), "preflight", req)
	if err != nil {
		t.Fatalf("preflight（誤りのあるデータ）: %v", err)
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.OK {
		t.Fatalf("誤りのあるデータが ok になりました: %s", res)
	}
}
