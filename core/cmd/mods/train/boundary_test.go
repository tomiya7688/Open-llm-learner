package main

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"trainTinyModel":"境界の試験で使う、小さな Transformer の成果物を作る補助"},
//
//	"処理":["小さな設定で一度学習し、成果物のフォルダを返す"],
//	"引数":{"t":"試験","data":"学習データのパス"},"戻り値":"成果物のフォルダ（str）"}
func trainTinyModel(t *testing.T, data string) string {
	t.Helper()
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	return dir
}

// {"責務":{"requireCode":"返った誤りが、期待する符号の誤りであることを確かめる"},
//
//	"処理":["CodedError として取り出し、符号を比べる"],"引数":{"t":"試験","err":"返った誤り","code":"期待する符号"}}
func requireCode(t *testing.T, err error, code string) {
	t.Helper()
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != code {
		t.Fatalf("%s が返るはず: %v", code, err)
	}
}

// {"責務":{"TestGenerateBoundaries":"生成の入力の境界（max_new_tokens の範囲外・負の温度）が INVALID_INPUT で止まることを確かめる"},
//
//	"処理":["小さな成果物を作り、範囲外の値を一つずつ渡す"]}
func TestGenerateBoundaries(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	cases := []map[string]any{
		{"max_new_tokens": 0},
		{"max_new_tokens": 4097},
		{"temperature": -0.5},
	}
	for _, extra := range cases {
		req := map[string]any{"model_dir": model, "prompt": "the ", "device": "cpu"}
		for k, v := range extra {
			req[k] = v
		}
		in, _ := json.Marshal(req)
		_, err := runTrainer(context.Background(), "generate", in)
		requireCode(t, err, "INVALID_INPUT")
	}
}

// {"責務":{"TestGreedyGenerationIsSeedFree":"温度 0（貪欲法）の生成は、乱数の種によらず同じ続きになることを確かめる"},
//
//	"処理":["種を変えて二回生成し、続きが一致することを確かめる"]}
func TestGreedyGenerationIsSeedFree(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	continuation := func(seed int) string {
		in, _ := json.Marshal(map[string]any{"model_dir": model, "prompt": "the ", "max_new_tokens": 12,
			"temperature": 0, "seed": seed, "device": "cpu"})
		raw, err := runTrainer(context.Background(), "generate", in)
		if err != nil {
			t.Fatalf("生成に失敗: %v", err)
		}
		var r struct {
			Continuation string `json:"continuation"`
		}
		_ = json.Unmarshal(raw, &r)
		return r.Continuation
	}
	if a, b := continuation(1), continuation(2); a != b {
		t.Fatalf("温度 0 の続きが種で変わった: %q と %q", a, b)
	}
}

// {"責務":{"TestEvaluateBoundaries":"評価の入力の境界（空のデータ・存在しないデータ）が止まることを確かめる"},
//
//	"処理":["空のデータと存在しないパスで評価し、誤りの符号を確かめる"]}
func TestEvaluateBoundaries(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	empty := filepath.Join(t.TempDir(), "empty.txt")
	if err := os.WriteFile(empty, nil, 0o644); err != nil {
		t.Fatal(err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": model, "dataset": empty, "device": "cpu"})
	_, err := runTrainer(context.Background(), "evaluate", in)
	requireCode(t, err, "INVALID_INPUT")

	missing, _ := json.Marshal(map[string]any{"model_dir": model,
		"dataset": filepath.Join(t.TempDir(), "no-such.txt"), "device": "cpu"})
	_, err = runTrainer(context.Background(), "evaluate", missing)
	if err == nil {
		t.Fatal("存在しないデータは誤りとして返るはず")
	}
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestEvaluateOutputMatchesDataset":"評価の bytes が、与えたデータの大きさと一致し、予測数が正であることを確かめる"},
//
//	"処理":["データの大きさを測り、評価の bytes と比べる","predicted_tokens が正であることを確かめる"]}
func TestEvaluateOutputMatchesDataset(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	model := trainTinyModel(t, data)
	info, err := os.Stat(data)
	if err != nil {
		t.Fatal(err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": model, "dataset": data, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "evaluate", in)
	if err != nil {
		t.Fatalf("評価に失敗: %v", err)
	}
	var r struct {
		Bytes     int64 `json:"bytes"`
		Predicted int   `json:"predicted_tokens"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	if r.Bytes != info.Size() {
		t.Fatalf("評価の bytes がデータの大きさと違う: %d と %d", r.Bytes, info.Size())
	}
	if r.Predicted <= 0 {
		t.Fatalf("予測の数が 0 以下: %d", r.Predicted)
	}
}

// {"責務":{"TestEvaluateReportsChars":"評価の結果に文字数が入り、バイト数と違うことを確かめる（日本語の文字は3バイト）"},
//
//	"処理":["日本語の行を繰り返したデータで評価し、chars が文字数、bytes がバイト数になることを確かめる"]}
func TestEvaluateReportsChars(t *testing.T) {
	requireTorch(t)
	model := trainTinyModel(t, writeCorpus(t))
	data := filepath.Join(t.TempDir(), "ja.txt")
	line := "あいうえお\n"
	if err := os.WriteFile(data, []byte(strings.Repeat(line, 20)), 0o644); err != nil {
		t.Fatal(err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": model, "dataset": data, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "evaluate", in)
	if err != nil {
		t.Fatalf("評価に失敗: %v", err)
	}
	var r struct {
		Bytes int64 `json:"bytes"`
		Chars int64 `json:"chars"`
	}
	if err := json.Unmarshal(raw, &r); err != nil {
		t.Fatal(err)
	}
	if r.Chars != 120 || r.Bytes != 320 {
		t.Fatalf("文字数とバイト数が違う: chars=%d bytes=%d（120 と 320 のはず）", r.Chars, r.Bytes)
	}
}
