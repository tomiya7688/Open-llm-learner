package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestEarlyStopAndInt8OverGo":"Go の入口から、早期終了（patience・eval_every）の学習と、int8 だけの成果物の生成を確かめる"},
//
//	"処理":["patience を付けて学習し、止めた段階と最良の段階が返ることを見る","int8 の書き出しをして model.pt を消し、generate で続きが返ることを見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに成果物を書く（テスト終了時に消える）",
//	"エラー":"学習・書き出し・生成が失敗、または結果の項目が期待と違う時は失敗させる"}
func TestEarlyStopAndInt8OverGo(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 40, "lr": 0.5, "device": "cpu",
		"patience": 1, "eval_every": 2})
	res, err := runTrainer(context.Background(), "train", in)
	if err != nil {
		t.Fatalf("train（早期終了）: %v", err)
	}
	var r struct {
		StoppedEarly bool `json:"stopped_early"`
		StoppedStep  int  `json:"stopped_step"`
		BestStep     int  `json:"best_step"`
	}
	if err := json.Unmarshal(res, &r); err != nil {
		t.Fatalf("結果の読み取り: %v", err)
	}
	if !r.StoppedEarly || r.StoppedStep <= 0 || r.BestStep <= 0 || r.BestStep > r.StoppedStep {
		t.Fatalf("早期終了の項目が期待と違います: %+v", r)
	}

	// int8 だけの成果物を作り、model.pt を消してから生成する
	out := filepath.Join(t.TempDir(), "int8")
	req, _ := json.Marshal(map[string]any{"model_dir": dir, "out_dir": out})
	if _, err := runTrainer(context.Background(), "int8_export", req); err != nil {
		t.Fatalf("int8_export: %v", err)
	}
	cfgRaw, err := os.ReadFile(filepath.Join(dir, "config.json"))
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(out, "config.json"), cfgRaw, 0o644); err != nil {
		t.Fatal(err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": out, "prompt": "the ", "max_new_tokens": 6,
		"device": "cpu", "seed": 0})
	gres, err := runTrainer(context.Background(), "generate", gen)
	if err != nil {
		t.Fatalf("generate（int8 だけの成果物）: %v", err)
	}
	var g struct {
		NewTokens int `json:"new_tokens"`
	}
	if err := json.Unmarshal(gres, &g); err != nil || g.NewTokens != 6 {
		t.Fatalf("int8 の生成の結果が期待と違います: %v %+v", err, g)
	}
}
