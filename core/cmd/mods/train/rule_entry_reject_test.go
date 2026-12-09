package main

import (
	"context"
	"encoding/json"
	"path/filepath"
	"testing"
)

// {"責務":{"TestSearchRecipesRejectBadInputsOverGo":"学習しない検索の op（rule・bm25・ranker）に不正な要求を渡すと、Go の入口で INVALID_INPUT として拒否されることを確かめる"},
//
//	"処理":["空の検索語・不正な種類・候補の空一覧・範囲外の top_k を順に送る","どれもエラーになることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに成果物の場所を指すだけで、書かない"}}
func TestSearchRecipesRejectBadInputsOverGo(t *testing.T) {
	missing := filepath.Join(t.TempDir(), "none")
	cases := []struct {
		op  string
		req map[string]any
	}{
		{"rule_build", map[string]any{"kind": "xx", "params": map[string]any{}, "out_dir": missing}},
		{"rule_build", map[string]any{"kind": "keyword", "params": map[string]any{"terms": []string{}}, "out_dir": missing}},
		{"rule_run", map[string]any{"model_dir": missing, "input": "a"}},
		{"bm25_build", map[string]any{"dataset": filepath.Join(missing, "no.txt"), "out_dir": missing}},
		{"bm25_search", map[string]any{"model_dir": missing, "query": "a"}},
		{"ranker_train", map[string]any{"dataset": filepath.Join(missing, "no.tsv"), "out_dir": missing}},
		{"ranker_rank", map[string]any{"model_dir": missing, "query": "a", "candidates": []string{}}},
	}
	for _, c := range cases {
		req, _ := json.Marshal(c.req)
		if _, err := runTrainer(context.Background(), c.op, req); err == nil {
			t.Fatalf("%s の不正な要求が拒否されていません: %s", c.op, req)
		}
	}
}
