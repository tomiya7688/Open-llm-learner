package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestRuleRecipeOverGo":"学習しない Recipe（keyword）を、rule_build から rule_run まで Go の入口から通し、照合の結果を確かめる"},
//
//	"処理":["keyword の rule.json を rule_build で作る","rule_run で全ての語が含まれる入力と含まれない入力を照合する","結果の matched を確かめる","不正な params を INVALID_INPUT として拒否する"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに rule.json を書く"}}
func TestRuleRecipeOverGo(t *testing.T) {
	out := filepath.Join(t.TempDir(), "rule")
	build, _ := json.Marshal(map[string]any{"kind": "keyword", "params": map[string]any{"terms": []string{"猫", "犬"}}, "out_dir": out})
	if _, err := runTrainer(context.Background(), "rule_build", build); err != nil {
		t.Fatalf("rule_build: %v", err)
	}
	if _, err := os.Stat(filepath.Join(out, "rule.json")); err != nil {
		t.Fatalf("rule.json が無い: %v", err)
	}
	for _, c := range []struct {
		input string
		want  bool
	}{{"猫と犬", true}, {"猫だけ", false}} {
		req, _ := json.Marshal(map[string]any{"model_dir": out, "input": c.input})
		res, err := runTrainer(context.Background(), "rule_run", req)
		if err != nil {
			t.Fatalf("rule_run: %v", err)
		}
		var got struct {
			Matched bool `json:"matched"`
		}
		if err := json.Unmarshal(res, &got); err != nil {
			t.Fatal(err)
		}
		if got.Matched != c.want {
			t.Fatalf("入力 %q の matched が %v で、想定 %v: %s", c.input, got.Matched, c.want, res)
		}
	}
	bad, _ := json.Marshal(map[string]any{"kind": "regex", "params": map[string]any{"pattern": "("}, "out_dir": out})
	if _, err := runTrainer(context.Background(), "rule_build", bad); err == nil {
		t.Fatal("コンパイルできない pattern が拒否されていません")
	}
}

// {"責務":{"TestBM25OverGo":"BM25 の検索を、bm25_build から bm25_search まで Go の入口から通し、最も関係の深い文書が先頭に来ることを確かめる"},
//
//	"処理":["文書ファイルを作る","bm25_build で成果物を作る","bm25_search で検索語の順位を得る","先頭の文書の番号を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに文書と成果物を書く"}}
func TestBM25OverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "docs.txt")
	if err := os.WriteFile(data, []byte("the cat sat\nthe dog ran\nzebra stripes\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "bm25")
	build, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out})
	if _, err := runTrainer(context.Background(), "bm25_build", build); err != nil {
		t.Fatalf("bm25_build: %v", err)
	}
	req, _ := json.Marshal(map[string]any{"model_dir": out, "query": "zebra", "top_k": 2})
	res, err := runTrainer(context.Background(), "bm25_search", req)
	if err != nil {
		t.Fatalf("bm25_search: %v", err)
	}
	var got struct {
		Results []struct {
			Doc int `json:"doc"`
		} `json:"results"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if len(got.Results) != 1 || got.Results[0].Doc != 2 {
		t.Fatalf("先頭の文書が想定と違います: %s", res)
	}
}

// {"責務":{"TestRankerOverGo":"線形の順位付けを、ranker_train から ranker_rank まで Go の入口から通し、語の一致した候補が先頭に来ることを確かめる"},
//
//	"処理":["組のデータを作る","ranker_train で成果物を作る","ranker_rank で候補を並べる","先頭の候補の番号を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに組のデータと成果物を書く"}}
func TestRankerOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "pairs.tsv")
	lines := "猫の餌 は何\t猫の餌の種類\t1\n猫の餌 は何\t天気予報\t0\n株価 の 推移\t株価の推移表\t1\n株価 の 推移\t猫の餌\t0\n"
	if err := os.WriteFile(data, []byte(lines), 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "ranker")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "epochs": 30, "lr": 0.5})
	if _, err := runTrainer(context.Background(), "ranker_train", train); err != nil {
		t.Fatalf("ranker_train: %v", err)
	}
	req, _ := json.Marshal(map[string]any{"model_dir": out, "query": "猫の餌 は何", "candidates": []string{"天気予報", "猫の餌の種類"}})
	res, err := runTrainer(context.Background(), "ranker_rank", req)
	if err != nil {
		t.Fatalf("ranker_rank: %v", err)
	}
	var got struct {
		Ranked []struct {
			Index int `json:"index"`
		} `json:"ranked"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if len(got.Ranked) != 2 || got.Ranked[0].Index != 1 {
		t.Fatalf("先頭の候補が想定と違います: %s", res)
	}
}
