package main

import (
	"context"
	"encoding/binary"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestExportWritesSafetensors":"学習した重みを safetensors として書き出し、ヘッダーと生データの対応を確かめる"},
//
//	"処理":["学習して export し、結果の大きさとファイルを比べる","ヘッダーの型・形・データの範囲を検査する"]}
func TestExportWritesSafetensors(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", train); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	out := filepath.Join(t.TempDir(), "model.safetensors")
	exp, _ := json.Marshal(map[string]any{"model_dir": dir, "out_path": out})
	res, err := runTrainer(context.Background(), "export", exp)
	if err != nil {
		t.Fatalf("書き出しに失敗: %v", err)
	}
	var got struct {
		Tensors    int   `json:"tensors"`
		Parameters int64 `json:"parameters"`
		Bytes      int64 `json:"bytes"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatalf("結果の形が不正: %v", err)
	}
	raw, err := os.ReadFile(out)
	if err != nil {
		t.Fatalf("書き出しファイルが無い: %v", err)
	}
	if int64(len(raw)) != got.Bytes {
		t.Fatalf("大きさが結果と違う: file=%d result=%d", len(raw), got.Bytes)
	}
	hlen := binary.LittleEndian.Uint64(raw[:8])
	if hlen%8 != 0 || 8+hlen > uint64(len(raw)) {
		t.Fatalf("ヘッダーの長さが不正: %d", hlen)
	}
	var header map[string]struct {
		Dtype       string   `json:"dtype"`
		Shape       []int64  `json:"shape"`
		DataOffsets [2]int64 `json:"data_offsets"`
	}
	if err := json.Unmarshal(raw[8:8+hlen], &header); err != nil {
		t.Fatalf("ヘッダーが JSON でない: %v", err)
	}
	dataLen := int64(len(raw)) - 8 - int64(hlen)
	var params, end int64
	count := 0
	for name, e := range header {
		if name == "__metadata__" {
			continue
		}
		count++
		if e.Dtype != "F32" {
			t.Fatalf("%s の型が F32 でない: %s", name, e.Dtype)
		}
		n := int64(1)
		for _, d := range e.Shape {
			n *= d
		}
		if e.DataOffsets[1]-e.DataOffsets[0] != n*4 {
			t.Fatalf("%s のデータの大きさが形と合わない", name)
		}
		params += n
		if e.DataOffsets[1] > end {
			end = e.DataOffsets[1]
		}
	}
	if count != got.Tensors || params != got.Parameters {
		t.Fatalf("テンソル数・パラメータ数が結果と違う: %d/%d, %d/%d", count, got.Tensors, params, got.Parameters)
	}
	if end != dataLen {
		t.Fatalf("データの範囲がファイルと合わない: end=%d data=%d", end, dataLen)
	}
}
