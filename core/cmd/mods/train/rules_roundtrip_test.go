package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestRulesRoundTripOverGo":"Go の入口から rules_build と rules_evaluate を通し、教師データが合う例だけになり、適合率が 0 から 1 の間で返ることを確かめる"},
//
//	"処理":["規則に合う例と合わない例を渡して rules_build を実行する","違反の例が入らず件数が返ることを見る","学習済みの成果物で rules_evaluate を実行し、適合率と総数を見る"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリに教師データと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、件数や適合率が期待と違えば失敗させる"}
func TestRulesRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	rules := map[string]any{"max_line_chars": 40, "must_end_with": "。", "forbidden": []string{"NG"}}
	out := filepath.Join(dir, "rules.txt")
	examples := []string{"末尾が違う", "NG です。"}
	for i := 0; i < 30; i++ {
		examples = append(examples, "良い文です。")
	}
	build, _ := json.Marshal(map[string]any{
		"examples": examples,
		"rules":    rules,
		"out":      out,
	})
	res, err := runTrainer(context.Background(), "rules_build", build)
	if err != nil {
		t.Fatalf("rules_build: %v", err)
	}
	var b struct {
		Written  int `json:"written"`
		Rejected int `json:"rejected"`
	}
	if err := json.Unmarshal(res, &b); err != nil || b.Written != 30 || b.Rejected != 2 {
		t.Fatalf("教師データの件数が期待と違います: %v %s", err, res)
	}
	data, err := os.ReadFile(out)
	if err != nil || strings.Contains(string(data), "NG") || strings.Contains(string(data), "末尾") {
		t.Fatalf("違反の例が教師データに入っています: %v %q", err, data)
	}
	train, _ := json.Marshal(map[string]any{"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2,
		"context": 8, "batch_size": 4, "seed": 0, "device": "cpu", "dataset": out,
		"out_dir": filepath.Join(dir, "m"), "steps": 5})
	if _, err := runTrainer(context.Background(), "train", train); err != nil {
		t.Fatalf("train: %v", err)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": filepath.Join(dir, "m"), "prompts": []string{"良", "文"},
		"rules": rules, "max_new_tokens": 8, "device": "cpu"})
	res, err = runTrainer(context.Background(), "rules_evaluate", ev)
	if err != nil {
		t.Fatalf("rules_evaluate: %v", err)
	}
	var e struct {
		PassRate float64 `json:"pass_rate"`
		Total    int     `json:"total"`
	}
	if err := json.Unmarshal(res, &e); err != nil || e.Total != 2 || e.PassRate < 0 || e.PassRate > 1 {
		t.Fatalf("適合率の結果が期待と違います: %v %s", err, res)
	}
}
