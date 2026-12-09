package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestContractCheckOverGo":"contract_check を Go の入口から呼び、列が欠けた行が ok を false にすることを確かめる"},
//
//	"処理":["正しい行と列の欠けた行を一時フォルダに書く","contract_check を runTrainer で呼ぶ","ok と valid を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに書く"}}
func TestContractCheckOverGo(t *testing.T) {
	dir := t.TempDir()
	good := filepath.Join(dir, "good.jsonl")
	bad := filepath.Join(dir, "bad.jsonl")
	if err := os.WriteFile(good, []byte(`{"text":"良い","label":"pos"}`+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(bad, []byte(`{"label":"pos"}`+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	contract := map[string]any{
		"inputs":  map[string]any{"text": map[string]any{"type": "string"}},
		"targets": map[string]any{"label": map[string]any{"type": "string"}},
	}
	var got struct {
		OK    bool `json:"ok"`
		Valid int  `json:"valid"`
	}
	req, _ := json.Marshal(map[string]any{"dataset": good, "contract": contract})
	res, err := runTrainer(context.Background(), "contract_check", req)
	if err != nil {
		t.Fatalf("contract_check: %v", err)
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if !got.OK || got.Valid != 1 {
		t.Fatalf("正しいデータの報告が想定と違います: %s", res)
	}
	req, _ = json.Marshal(map[string]any{"dataset": bad, "contract": contract})
	res, err = runTrainer(context.Background(), "contract_check", req)
	if err != nil {
		t.Fatalf("contract_check（誤りのあるデータ）: %v", err)
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got.OK {
		t.Fatalf("列の欠けたデータが ok になりました: %s", res)
	}
}
