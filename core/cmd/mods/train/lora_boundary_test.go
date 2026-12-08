package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"loraTrainInput":"LoRA の境界試験の学習入力（JSON）を組み立てる補助"},
//
//	"処理":["小さな Transformer の設定に、LoRA の rank を足す"],
//	"引数":{"data":"学習データのパス","out":"成果物のフォルダ","rank":"lora_rank の値"},"戻り値":"標準入力に渡す JSON"}
func loraTrainInput(data, out string, rank int) json.RawMessage {
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu", "lora_rank": rank})
	return in
}

// {"責務":{"TestLoRARankOutOfRangeIsInvalid":"lora_rank が範囲外（負・d_model 超え）の時は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["範囲外の rank で学習し、符号を確かめる"]}
func TestLoRARankOutOfRangeIsInvalid(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	for _, rank := range []int{-1, 17} {
		_, err := runTrainer(context.Background(), "train", loraTrainInput(data, filepath.Join(t.TempDir(), "m"), rank))
		requireCode(t, err, "INVALID_INPUT")
	}
}

// {"責務":{"TestLoRAModelCanBeEvaluated":"LoRA で学習した成果物は、補正を重みに足し込んだ後も評価と生成ができることを確かめる"},
//
//	"処理":["rank 4 で学習し、評価の損失が有限で、生成が続きを返すことを確かめる"]}
func TestLoRAModelCanBeEvaluated(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	model := filepath.Join(t.TempDir(), "lora")
	if _, err := runTrainer(context.Background(), "train", loraTrainInput(data, model, 4)); err != nil {
		t.Fatalf("LoRA の学習に失敗: %v", err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": model, "dataset": data, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "evaluate", in)
	if err != nil {
		t.Fatalf("LoRA の成果物の評価に失敗: %v", err)
	}
	var r struct {
		Loss float64 `json:"loss"`
	}
	if err := json.Unmarshal(raw, &r); err != nil || r.Loss <= 0 {
		t.Fatalf("評価の損失が正の有限な値にならない: %v %v", r.Loss, err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": model, "prompt": "the ", "max_new_tokens": 8, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "generate", gen); err != nil {
		t.Fatalf("LoRA の成果物の生成に失敗: %v", err)
	}
}
