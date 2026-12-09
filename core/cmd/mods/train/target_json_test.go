package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestTargetJsonOverGo":"target_json_check を Go の入口から呼び、誤りのある行が ok を false にすることを確かめる"},
//
//	"処理":["正しい行と誤りのある行を一時フォルダに書く","target_json_check を runTrainer で呼ぶ","ok と valid を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに書く"}}
func TestTargetJsonOverGo(t *testing.T) {
	dir := t.TempDir()
	good := filepath.Join(dir, "good.jsonl")
	bad := filepath.Join(dir, "bad.jsonl")
	if err := os.WriteFile(good, []byte(`{"target":{"label":"pos"}}`+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(bad, []byte(`{"target":{"score":1}}`+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	var got struct {
		OK    bool `json:"ok"`
		Valid int  `json:"valid"`
	}
	req, _ := json.Marshal(map[string]any{"dataset": good, "required_keys": []string{"label"}})
	res, err := runTrainer(context.Background(), "target_json_check", req)
	if err != nil {
		t.Fatalf("target_json_check: %v", err)
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if !got.OK || got.Valid != 1 {
		t.Fatalf("正しいデータの報告が想定と違います: %s", res)
	}
	req, _ = json.Marshal(map[string]any{"dataset": bad, "required_keys": []string{"label"}})
	res, err = runTrainer(context.Background(), "target_json_check", req)
	if err != nil {
		t.Fatalf("target_json_check（誤りのあるデータ）: %v", err)
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.OK {
		t.Fatalf("誤りのあるデータが ok になりました: %s", res)
	}
}
