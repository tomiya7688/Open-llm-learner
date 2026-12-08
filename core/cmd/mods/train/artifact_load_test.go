package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"editConfig":"成果物の config.json を読み、項目を書き換えて保存する補助（壊れた成果物を作る）"},
//
//	"処理":["config.json を読み、項目を消すか変えて書き戻す"],
//	"引数":{"dir":"成果物のフォルダ","change":"変える処理"},"戻り値":"なし（失敗は試験を止める）"}
func editConfig(t *testing.T, dir string, change func(map[string]any)) {
	t.Helper()
	path := filepath.Join(dir, "config.json")
	raw, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	var cfg map[string]any
	if err := json.Unmarshal(raw, &cfg); err != nil {
		t.Fatal(err)
	}
	change(cfg)
	out, _ := json.Marshal(cfg)
	if err := os.WriteFile(path, out, 0o644); err != nil {
		t.Fatal(err)
	}
}

// {"責務":{"TestBrokenArtifactsAreInvalid":"成果物の config.json が欠けた・形式が違う・構造が重みと合わない時は、どれも生成で INVALID_INPUT になることを確かめる"},
//
//	"処理":["正しい成果物を三通りに壊し、生成が INVALID_INPUT で止まることを確かめる"]}
func TestBrokenArtifactsAreInvalid(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	cases := map[string]func(map[string]any){
		"必須の項目（d_model）が無い": func(c map[string]any) { delete(c, "d_model") },
		"形式の印が違う":           func(c map[string]any) { c["format"] = "other" },
		"構造が重みと合わない":        func(c map[string]any) { c["d_model"] = float64(32) },
	}
	for name, change := range cases {
		t.Run(name, func(t *testing.T) {
			dir := trainTinyModel(t, data)
			editConfig(t, dir, change)
			in, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the ", "max_new_tokens": 4, "device": "cpu"})
			_, err := runTrainer(context.Background(), "generate", in)
			requireCode(t, err, "INVALID_INPUT")
		})
	}
}
