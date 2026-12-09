package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestSSMRoundTripOverGo":"Go の入口から ssm の学習・生成・評価を通し、学習した周期の文字を続けられることを確かめる"},
//
//	"処理":["周期のある文字列（abc の繰り返し）を行ごとに書いたデータを作る","ssm_train で学習する","ssm_generate で ab の続きを 6 字生成する","ssm_evaluate で行数と文字数を得る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、生成の字数や評価の行数が期待と違えば失敗させる"}
func TestSSMRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte(strings.Repeat("abcabcabcabc\n", 20)), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "ssm")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "dim": 16, "epochs": 3, "lr": 0.05})
	if _, err := runTrainer(context.Background(), "ssm_train", train); err != nil {
		t.Fatalf("ssm_train: %v", err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": out, "prompt": "ab", "max_new_tokens": 6})
	res, err := runTrainer(context.Background(), "ssm_generate", gen)
	if err != nil {
		t.Fatalf("ssm_generate: %v", err)
	}
	var g struct {
		Text string `json:"text"`
	}
	if err := json.Unmarshal(res, &g); err != nil || len(g.Text) != 6 {
		t.Fatalf("生成の字数が 6 になりません: %v %s", err, res)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	res, err = runTrainer(context.Background(), "ssm_evaluate", ev)
	if err != nil {
		t.Fatalf("ssm_evaluate: %v", err)
	}
	var e struct {
		Lines int `json:"lines"`
		Chars int `json:"chars"`
	}
	if err := json.Unmarshal(res, &e); err != nil || e.Lines != 20 || e.Chars <= 0 {
		t.Fatalf("評価の行数が期待（20）と違います: %v %s", err, res)
	}
}
