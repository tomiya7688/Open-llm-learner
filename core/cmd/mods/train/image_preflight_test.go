package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestImagePreflightOverGo":"image_preflight を Go の入口から呼び、正しいデータが ok になり、形の誤りが報告されることを確かめる"},
//
//	"処理":["正しい画像付きデータと、大きさの誤ったデータを一時フォルダに書く","image_preflight を runTrainer で呼ぶ","ok の値を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに書く"}}
func TestImagePreflightOverGo(t *testing.T) {
	dir := t.TempDir()
	good := filepath.Join(dir, "good.json")
	bad := filepath.Join(dir, "bad.json")
	gray := func(h, w int) [][]int {
		rows := make([][]int, h)
		for i := range rows {
			rows[i] = make([]int, w)
		}
		return rows
	}
	goodRaw, _ := json.Marshal([]map[string]any{{"pixels": gray(4, 4), "text": "黒い"}})
	badRaw, _ := json.Marshal([]map[string]any{{"pixels": gray(3, 4), "text": "黒い"}})
	if err := os.WriteFile(good, goodRaw, 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(bad, badRaw, 0o644); err != nil {
		t.Fatal(err)
	}
	for path, wantOK := range map[string]bool{good: true, bad: false} {
		req, _ := json.Marshal(map[string]any{"dataset": path})
		res, err := runTrainer(context.Background(), "image_preflight", req)
		if err != nil {
			t.Fatalf("image_preflight: %v", err)
		}
		var got struct {
			OK bool `json:"ok"`
		}
		if err := json.Unmarshal(res, &got); err != nil {
			t.Fatal(err)
		}
		if got.OK != wantOK {
			t.Fatalf("ok が想定と違います（%s）: %s", path, res)
		}
	}
}
