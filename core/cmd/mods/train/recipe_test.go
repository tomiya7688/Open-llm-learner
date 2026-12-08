package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"recipeTrainInput":"Recipe を添えた学習入力（JSON）を組み立てる補助"},
//
//	"処理":["小さな学習の共通の設定に、要求の追加の値と recipe を足す"],
//	"引数":{"data":"学習データのパス","out":"成果物のフォルダ","extra":"要求の追加の値","recipe":"Recipe（無ければ nil）"},
//	"戻り値":"標準入力に渡す JSON"}
func recipeTrainInput(data, out string, extra map[string]any, recipe any) json.RawMessage {
	req := map[string]any{"dataset": data, "out_dir": out, "d_model": 16, "n_head": 2, "n_layer": 1,
		"context": 16, "batch_size": 4, "steps": 3, "device": "cpu"}
	for k, v := range extra {
		req[k] = v
	}
	if recipe != nil {
		req["recipe"] = recipe
	}
	in, _ := json.Marshal(req)
	return in
}

// {"責務":{"trainedArch":"学習の結果から、使われた構造（arch）を取り出す補助"},
//
//	"処理":["学習の結果の JSON を読み、arch を返す"],"引数":{"t":"試験","raw":"学習の結果"},"戻り値":"構造（str）"}
func trainedArch(t *testing.T, raw json.RawMessage) string {
	t.Helper()
	var r struct {
		Arch string `json:"arch"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	return r.Arch
}

// {"責務":{"TestRecipeSuppliesSettings":"Recipe の settings が、要求に無い設定として使われることを確かめる"},
//
//	"処理":["Recipe で arch を lstm にして学習し、使われた構造が lstm になることを確かめる"]}
func TestRecipeSuppliesSettings(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	recipe := map[string]any{"id": "tiny-lstm", "settings": map[string]any{"arch": "lstm"}}
	raw, err := runTrainer(context.Background(), "train",
		recipeTrainInput(data, filepath.Join(t.TempDir(), "m"), nil, recipe))
	if err != nil {
		t.Fatalf("Recipe を添えた学習に失敗: %v", err)
	}
	if got := trainedArch(t, raw); got != "lstm" {
		t.Fatalf("Recipe の arch が使われていない: %s", got)
	}
}

// {"責務":{"TestRequestOverridesRecipe":"要求に書いた値が、Recipe の値より優先されることを確かめる"},
//
//	"処理":["Recipe は lstm、要求は transformer として学習し、使われた構造が transformer になることを確かめる"]}
func TestRequestOverridesRecipe(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	recipe := map[string]any{"id": "tiny-lstm", "settings": map[string]any{"arch": "lstm"}}
	raw, err := runTrainer(context.Background(), "train",
		recipeTrainInput(data, filepath.Join(t.TempDir(), "m"), map[string]any{"arch": "transformer"}, recipe))
	if err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	if got := trainedArch(t, raw); got != "transformer" {
		t.Fatalf("要求の値が Recipe より優先されていない: %s", got)
	}
}

// {"責務":{"TestBadRecipeIsInvalidInput":"Recipe の形が違う時（id が無い・未知のキー）は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["id の無い Recipe と、未知のキーのある Recipe で学習し、符号を確かめる"]}
func TestBadRecipeIsInvalidInput(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	bad := []any{
		map[string]any{"settings": map[string]any{"arch": "lstm"}},
		map[string]any{"id": "x", "settings": map[string]any{"no_such_key": 1}},
	}
	for _, recipe := range bad {
		_, err := runTrainer(context.Background(), "train",
			recipeTrainInput(data, filepath.Join(t.TempDir(), "m"), nil, recipe))
		requireCode(t, err, "INVALID_INPUT")
	}
}
