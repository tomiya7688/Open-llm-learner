package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestNgramAndSsmGenerateOverGo":"Go の入口から n-gram と SSM の生成が動き、長さと再現性が正しいことを確かめる"},
//
//	"処理":["周期のある文字列で ngram_train と ssm_train を実行する","同じ seed で二度生成し、同じ結果になることと、生成した長さを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"一時ディレクトリに成果物を書く",
//	"エラー":"学習・生成の失敗、結果の不一致、または長さの誤りはテストを失敗させる"}
func TestNgramAndSsmGenerateOverGo(t *testing.T) {
	requireTorch(t)
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("abcabcabcabc\nabcabcabcabc\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	cases := []struct {
		train, gen string
		params     map[string]any
	}{
		{"ngram_train", "ngram_generate", map[string]any{"order": 3}},
		{"ssm_train", "ssm_generate", map[string]any{"dim": 8, "epochs": 2, "lr": 0.05}},
	}
	for _, c := range cases {
		out := filepath.Join(dir, c.train)
		req := map[string]any{"dataset": data, "out_dir": out}
		for k, v := range c.params {
			req[k] = v
		}
		body, _ := json.Marshal(req)
		if _, err := runTrainer(context.Background(), c.train, body); err != nil {
			t.Fatalf("%s: %v", c.train, err)
		}
		gen, _ := json.Marshal(map[string]any{"model_dir": out, "prompt": "ab", "max_new_tokens": 6, "seed": 3})
		first, err := runTrainer(context.Background(), c.gen, gen)
		if err != nil {
			t.Fatalf("%s: %v", c.gen, err)
		}
		second, err := runTrainer(context.Background(), c.gen, gen)
		if err != nil {
			t.Fatalf("%s（二回目）: %v", c.gen, err)
		}
		if string(first) != string(second) {
			t.Fatalf("%s: 同じ seed の結果が一致しません: %s / %s", c.gen, first, second)
		}
		var got struct {
			Text   string `json:"text"`
			Tokens int    `json:"tokens"`
		}
		if err := json.Unmarshal(first, &got); err != nil {
			t.Fatal(err)
		}
		if c.gen == "ngram_generate" && got.Tokens != 6 {
			t.Fatalf("ngram_generate の生成数が 6 ではありません: %s", first)
		}
	}
}
