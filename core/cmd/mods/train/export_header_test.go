package main

import (
	"context"
	"encoding/binary"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestExportHeaderMatchesResult":"書き出した safetensors のヘッダーのテンソル数とパラメータ数が、export の結果と一致することを確かめる"},
//
//	"処理":["小さく学習して export する","ヘッダーを読み、テンソルの数と形から数えた要素数を、結果の値と比べる"]}
func TestExportHeaderMatchesResult(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	out := filepath.Join(t.TempDir(), "model.safetensors")
	in, _ := json.Marshal(map[string]any{"model_dir": model, "out_path": out})
	raw, err := runTrainer(context.Background(), "export", in)
	if err != nil {
		t.Fatalf("書き出しに失敗: %v", err)
	}
	var r struct {
		Tensors    int   `json:"tensors"`
		Parameters int64 `json:"parameters"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	data, err := os.ReadFile(out)
	if err != nil {
		t.Fatal(err)
	}
	headLen := binary.LittleEndian.Uint64(data[:8])
	var head map[string]struct {
		Shape []int64 `json:"shape"`
	}
	if err := json.Unmarshal(data[8:8+headLen], &head); err != nil {
		t.Fatalf("ヘッダーが読めない: %v", err)
	}
	count := 0
	var params int64
	for name, tensor := range head {
		if name == "__metadata__" {
			continue
		}
		count++
		n := int64(1)
		for _, d := range tensor.Shape {
			n *= d
		}
		params += n
	}
	if count != r.Tensors {
		t.Fatalf("テンソル数がヘッダーと結果で違う: ヘッダー %d・結果 %d", count, r.Tensors)
	}
	if params != r.Parameters {
		t.Fatalf("パラメータ数がヘッダーと結果で違う: ヘッダー %d・結果 %d", params, r.Parameters)
	}
}

// {"責務":{"TestExportWithoutWeightsIsInvalid":"重みの無い成果物を書き出そうとした時は INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["学習した成果物から model.pt を消し、書き出して符号を確かめる"]}
func TestExportWithoutWeightsIsInvalid(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	if err := os.Remove(filepath.Join(model, "model.pt")); err != nil {
		t.Fatal(err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": model, "out_path": filepath.Join(t.TempDir(), "x.safetensors")})
	_, err := runTrainer(context.Background(), "export", in)
	requireCode(t, err, "INVALID_INPUT")
}
