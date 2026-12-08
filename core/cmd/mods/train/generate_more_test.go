package main

import (
	"context"
	"encoding/json"
	"strings"
	"testing"
)

// {"責務":{"generateOnce":"生成を一度行い、結果の構造体を返す補助（試験の重複を減らす）"},
//
//	"処理":["入力を JSON にして generate を呼び、結果を解く"],
//	"引数":{"model":"成果物のフォルダ","prompt":"プロンプト","temperature":"温度","seed":"乱数の種"},
//	"戻り値":{"text":"結果の全体","continuation":"続き","newTokens":"新しく作った数"}}
func generateOnce(t *testing.T, model, prompt string, temperature float64, seed int) (string, string, int) {
	t.Helper()
	in, _ := json.Marshal(map[string]any{"model_dir": model, "prompt": prompt, "max_new_tokens": 24,
		"temperature": temperature, "seed": seed, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "generate", in)
	if err != nil {
		t.Fatalf("生成に失敗: %v", err)
	}
	var r struct {
		Text         string `json:"text"`
		Continuation string `json:"continuation"`
		NewTokens    int    `json:"new_tokens"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	return r.Text, r.Continuation, r.NewTokens
}

// {"責務":{"TestSampledSameSeedReproduces":"温度を持つ生成（サンプリング）は、同じ種なら同じ続きになることを確かめる"},
//
//	"処理":["温度 0.8 で同じ種を二回使い、続きが一致することを確かめる"]}
func TestSampledSameSeedReproduces(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	_, a, _ := generateOnce(t, model, "the ", 0.8, 7)
	_, b, _ := generateOnce(t, model, "the ", 0.8, 7)
	if a != b {
		t.Fatalf("同じ種で続きが変わった: %q と %q", a, b)
	}
}

// {"責務":{"TestLongPromptIsAccepted":"文脈（context）より長いプロンプトでも生成でき、末尾の文脈で続きを作ることを確かめる"},
//
//	"処理":["context の十倍の長さのプロンプトで生成し、新しい token 数と本文の先頭が一致することを確かめる"]}
func TestLongPromptIsAccepted(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	prompt := strings.Repeat("the cat sat. ", 14)
	text, continuation, n := generateOnce(t, model, prompt, 0, 1)
	if n != 24 || continuation == "" {
		t.Fatalf("長いプロンプトの生成が不完全: new_tokens=%d continuation=%q", n, continuation)
	}
	if !strings.HasPrefix(text, prompt) {
		t.Fatalf("結果の先頭がプロンプトと一致しない")
	}
}

// {"責務":{"TestEmptyPromptIsInvalid":"空のプロンプトは INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["prompt に空文字を渡し、INVALID_INPUT になることを確かめる"]}
func TestEmptyPromptIsInvalid(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	in, _ := json.Marshal(map[string]any{"model_dir": model, "prompt": "", "device": "cpu"})
	_, err := runTrainer(context.Background(), "generate", in)
	if err == nil {
		t.Fatal("空のプロンプトが通った")
	}
	requireCode(t, err, "INVALID_INPUT")
}
