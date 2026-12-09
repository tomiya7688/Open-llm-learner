package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"trainWithRecipe":"Recipe の id と arch を指定して小さな学習を行い、成果物の config.json を読む試験の補助"},
//
//	"処理":["小さな学習に recipe を足して学習し、config.json の辞書を返す"],
//	"引数":{"t":"試験","recipe_id":"Recipe の id","arch":"構造（transformer か lstm）"},"戻り値":{"cfg":"config.json の辞書"}}
func trainWithRecipe(t *testing.T, recipeID, arch string) map[string]any {
	t.Helper()
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu", "arch": arch,
		"recipe": map[string]any{"id": recipeID, "settings": map[string]any{}}})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, "config.json"))
	if err != nil {
		t.Fatal(err)
	}
	var cfg map[string]any
	if err := json.Unmarshal(raw, &cfg); err != nil {
		t.Fatal(err)
	}
	return cfg
}

// {"責務":{"TestCatalogRecipeVersionIsRecorded":"公式カタログの言語モデルで学習すると、id と版が成果物に残ることを確かめる"}}
func TestCatalogRecipeVersionIsRecorded(t *testing.T) {
	requireTorch(t)
	cfg := trainWithRecipe(t, "small-decoder-generator", "transformer")
	catalog, ok := cfg["recipe_catalog"].(map[string]any)
	if !ok || catalog["id"] != "small-decoder-generator" || catalog["version"] != float64(1) {
		t.Fatalf("カタログの id と版が残っていない: %v", cfg["recipe_catalog"])
	}
}

// {"責務":{"TestCatalogRecipeWithOtherArchIsInvalid":"カタログの id と構造（arch）が食い違う時は、INVALID_INPUT で止まることを確かめる"}}
func TestCatalogRecipeWithOtherArchIsInvalid(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": filepath.Join(t.TempDir(), "m"),
		"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu",
		"arch": "lstm", "recipe": map[string]any{"id": "small-decoder-generator", "settings": map[string]any{}}})
	_, err := runTrainer(context.Background(), "train", in)
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestUncatalogedRecipeIsNotMatched":"カタログに無い id の Recipe は学習を止めず、カタログの記録を空（null）にすることを確かめる"}}
func TestUncatalogedRecipeIsNotMatched(t *testing.T) {
	requireTorch(t)
	cfg := trainWithRecipe(t, "lm-my-own-v1", "transformer")
	if cfg["recipe_catalog"] != nil {
		t.Fatalf("カタログに無い id が照合された: %v", cfg["recipe_catalog"])
	}
	if cfg["recipe_id"] != "lm-my-own-v1" {
		t.Fatalf("Recipe の id が残っていない: %v", cfg["recipe_id"])
	}
}
