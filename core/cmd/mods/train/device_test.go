package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestCudaWithoutGPUIsInvalid":"GPU が無いのに cuda を指定した時は INVALID_INPUT で止まることを確かめる（GPU のある環境では試験を飛ばす）"},
//
//	"処理":["device に cuda を指定して生成し、成功したら GPU のある環境なので試験を飛ばす。失敗なら INVALID_INPUT を確かめる"]}
func TestCudaWithoutGPUIsInvalid(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	in, _ := json.Marshal(map[string]any{"model_dir": model, "prompt": "the ", "max_new_tokens": 2, "device": "cuda"})
	if _, err := runTrainer(context.Background(), "generate", in); err == nil {
		t.Skip("GPU のある環境では、cuda の指定は成功する")
	} else {
		requireCode(t, err, "INVALID_INPUT")
	}
}
