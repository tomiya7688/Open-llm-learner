package main

import (
	"context"
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestPruneQuantizeEvaluateOverGo":"Go の入口から train → prune → quantize → evaluate を順に通し、派生の記録と損失が有限であることを確かめる"},
//
//	"処理":["小さな transformer を学習する","prune で 30% を 0 にした派生を作る","派生を fp16 に量子化する（データ付き、損失の差を記録）","量子化した成果物を evaluate で読み、損失が有限であることを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに学習・派生・量子化の成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、記録の形式や損失が期待と違えば失敗させる"}
func TestPruneQuantizeEvaluateOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte(strings.Repeat("the cat sat on the mat. ", 40)), 0o644); err != nil {
		t.Fatal(err)
	}
	src := filepath.Join(dir, "src")
	train, _ := json.Marshal(map[string]any{"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2,
		"context": 8, "batch_size": 4, "seed": 0, "device": "cpu", "dataset": data, "out_dir": src, "steps": 20})
	if _, err := runTrainer(context.Background(), "train", train); err != nil {
		t.Fatalf("train: %v", err)
	}
	pruned := filepath.Join(dir, "pruned")
	pr, _ := json.Marshal(map[string]any{"model_dir": src, "out_dir": pruned, "ratio": 0.3, "dataset": data})
	res, err := runTrainer(context.Background(), "prune", pr)
	if err != nil {
		t.Fatalf("prune: %v", err)
	}
	var p struct {
		ZeroFraction float64 `json:"zero_fraction"`
		LossDelta    float64 `json:"loss_delta"`
	}
	if err := json.Unmarshal(res, &p); err != nil || p.ZeroFraction < 0.25 || math.IsNaN(p.LossDelta) {
		t.Fatalf("prune の結果が期待と違います: %v %s", err, res)
	}
	quant := filepath.Join(dir, "quant")
	qr, _ := json.Marshal(map[string]any{"model_dir": pruned, "out_dir": quant, "level": "fp16", "dataset": data})
	res, err = runTrainer(context.Background(), "quantize", qr)
	if err != nil {
		t.Fatalf("quantize: %v", err)
	}
	var q struct {
		Level     string  `json:"level"`
		LossQuant float64 `json:"loss_quant"`
	}
	if err := json.Unmarshal(res, &q); err != nil || q.Level != "fp16" || math.IsNaN(q.LossQuant) {
		t.Fatalf("quantize の結果が期待と違います: %v %s", err, res)
	}
	if _, err := os.Stat(filepath.Join(quant, "quant.json")); err != nil {
		t.Fatalf("量子化の記録（quant.json）がありません: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": quant, "dataset": data, "device": "cpu"})
	res, err = runTrainer(context.Background(), "evaluate", ev)
	if err != nil {
		t.Fatalf("evaluate（量子化後）: %v", err)
	}
	var e struct {
		Loss float64 `json:"loss"`
	}
	if err := json.Unmarshal(res, &e); err != nil || math.IsNaN(e.Loss) || math.IsInf(e.Loss, 0) {
		t.Fatalf("量子化後の損失が有限になりません: %v %s", err, res)
	}
}
