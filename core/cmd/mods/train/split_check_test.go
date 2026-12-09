package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestSplitCheckOverGo":"split_check を Go の入口から呼び、test と train の重なりが ok を false にすることを確かめる"},
//
//	"処理":["重なる train と test を書く","split_check を runTrainer で呼ぶ","ok が false になることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに書く"}}
func TestSplitCheckOverGo(t *testing.T) {
	dir := t.TempDir()
	tr := filepath.Join(dir, "train.txt")
	te := filepath.Join(dir, "test.txt")
	if err := os.WriteFile(tr, []byte("pos\tよい\nneg\t悪い\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(te, []byte("pos\tよい\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ := json.Marshal(map[string]any{"train": tr, "test": te})
	res, err := runTrainer(context.Background(), "split_check", req)
	if err != nil {
		t.Fatalf("split_check: %v", err)
	}
	var got struct {
		OK bool `json:"ok"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.OK {
		t.Fatalf("重なりがあるのに ok になりました: %s", res)
	}
}
