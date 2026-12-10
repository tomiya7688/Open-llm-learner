package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestInt8ExportOverGo":"Go の入口から学習した成果物を int8 に書き出し、記録の形式と誤差の上限、元より小さいことを確かめる"},
//
//	"処理":["小さい Transformer を学習する","int8_export で書き出す","記録の形式・誤差・大きさを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに成果物を書く（テスト終了時に消える）",
//	"エラー":"学習・書き出しが失敗、記録が期待と違う時は失敗させる"}
func TestInt8ExportOverGo(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 3, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("train: %v", err)
	}
	out := filepath.Join(t.TempDir(), "int8")
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "out_dir": out})
	res, err := runTrainer(context.Background(), "int8_export", req)
	if err != nil {
		t.Fatalf("int8_export: %v", err)
	}
	var rec struct {
		Format      string  `json:"format"`
		Bytes       int64   `json:"bytes"`
		SourceBytes int64   `json:"source_bytes"`
		MaxAbsError float64 `json:"max_abs_error"`
	}
	if err := json.Unmarshal(res, &rec); err != nil {
		t.Fatalf("記録の読み取り: %v", err)
	}
	if rec.Format != "open-llm-learner.int8" {
		t.Fatalf("形式が違います: %q", rec.Format)
	}
	if rec.Bytes <= 0 || rec.Bytes >= rec.SourceBytes {
		t.Fatalf("int8 が元より小さくありません: %d >= %d", rec.Bytes, rec.SourceBytes)
	}
	if rec.MaxAbsError < 0 || rec.MaxAbsError > 0.1 {
		t.Fatalf("誤差が大きすぎます: %v", rec.MaxAbsError)
	}
	if _, err := os.Stat(filepath.Join(out, "model_int8.pt")); err != nil {
		t.Fatalf("model_int8.pt がありません: %v", err)
	}
}
