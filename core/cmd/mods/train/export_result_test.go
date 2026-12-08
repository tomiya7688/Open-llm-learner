package main

import (
	"context"
	"encoding/binary"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestExportResultMatchesFile":"書き出しの結果（テンソル数・パラメータ数・大きさ）が、書いた safetensors の実際の内容と一致することを確かめる"},
//
//	"処理":["小さな成果物を書き出し、結果の値をファイルのヘッダーと大きさから数えた値と比べる"]}
func TestExportResultMatchesFile(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	out := filepath.Join(t.TempDir(), "model.safetensors")
	in, _ := json.Marshal(map[string]any{"model_dir": model, "out_path": out})
	raw, err := runTrainer(context.Background(), "export", in)
	if err != nil {
		t.Fatalf("書き出しに失敗: %v", err)
	}
	var res struct {
		Tensors    int   `json:"tensors"`
		Parameters int64 `json:"parameters"`
		Bytes      int64 `json:"bytes"`
	}
	if err := json.Unmarshal(raw, &res); err != nil {
		t.Fatal(err)
	}
	data, err := os.ReadFile(out)
	if err != nil {
		t.Fatal(err)
	}
	if res.Bytes != int64(len(data)) {
		t.Fatalf("結果の大きさとファイルの大きさが違う: %d と %d", res.Bytes, len(data))
	}
	n := binary.LittleEndian.Uint64(data[:8])
	var header map[string]struct {
		Shape []int64 `json:"shape"`
	}
	if err := json.Unmarshal(data[8:8+n], &header); err != nil {
		t.Fatal(err)
	}
	var tensors int
	var params int64
	for name, info := range header {
		if name == "__metadata__" {
			continue
		}
		tensors++
		p := int64(1)
		for _, d := range info.Shape {
			p *= d
		}
		params += p
	}
	if tensors != res.Tensors || params != res.Parameters {
		t.Fatalf("テンソル数・パラメータ数が違う: 結果 %d・%d、ファイル %d・%d", res.Tensors, res.Parameters, tensors, params)
	}
}
