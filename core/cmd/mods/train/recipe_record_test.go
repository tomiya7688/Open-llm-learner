package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestRecipeIDIsRecorded":"Recipe を使った学習の id が config.json と train_log.json に残ることを確かめる"},
//
//	"処理":["recipe の id を付けて学習し、二つの記録に同じ id が入ることを確かめる"]}
func TestRecipeIDIsRecorded(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "recipe")
	recipe := map[string]any{"id": "lm-tiny-v1", "settings": map[string]any{"d_model": 16, "n_head": 2}}
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 5, "recipe": recipe})); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	for _, name := range []string{"config.json", "train_log.json"} {
		raw, err := os.ReadFile(filepath.Join(dir, name))
		if err != nil {
			t.Fatal(err)
		}
		if !strings.Contains(string(raw), `"recipe_id": "lm-tiny-v1"`) {
			t.Fatalf("%s に Recipe の id が無い", name)
		}
	}
}

// {"責務":{"TestRecipeIDIsNotOverridable":"要求の値で recipe_id を書いても、記録は recipe の id になり、利用者は偽の id を入れられないことを確かめる"},
//
//	"処理":["recipe_id を直接渡した学習の記録に、その値が入らないことを確かめる"]}
func TestRecipeIDIsNotOverridable(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "plain")
	if _, err := runTrainer(context.Background(), "train", lstmTrainInput(data, dir, map[string]any{"steps": 5, "recipe_id": "fake"})); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "train_log.json"))
	if err != nil {
		t.Fatal(err)
	}
	var log map[string]any
	if err := json.Unmarshal(raw, &log); err != nil {
		t.Fatal(err)
	}
	if log["recipe_id"] != nil {
		t.Fatalf("Recipe を使わないのに id が入った: %v", log["recipe_id"])
	}
}
