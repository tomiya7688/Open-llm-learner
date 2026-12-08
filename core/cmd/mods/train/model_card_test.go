package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestModelCardIsWritten":"学習で成果物の説明書（model_card.md）が書かれ、構造と検証の損失が入ることを確かめる"},
//
//	"処理":["小さく学習する","model_card.md の有無と、構造・検証の損失の行を確かめる"]}
func TestModelCardIsWritten(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "model_card.md"))
	if err != nil {
		t.Fatalf("model_card.md が無い: %v", err)
	}
	text := string(raw)
	for _, want := range []string{"transformer", "検証の損失", "複雑さ", "model.pt"} {
		if !strings.Contains(text, want) {
			t.Fatalf("説明書に %q が無い:\n%s", want, text)
		}
	}
}
