package main

import (
	"context"
	"encoding/json"
	"errors"
	"math"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// {"責務":{"requireTorch":"PyTorch が使えない環境では試験を飛ばす（学習の試験は PyTorch が要る）"},
//
//	"引数":{"t":"試験の枠"}}
func requireTorch(t *testing.T) {
	t.Helper()
	if testing.Short() {
		t.Skip("-short では PyTorch の学習を飛ばす")
	}
	if err := exec.Command(pythonCommand(), "-c", "import torch").Run(); err != nil {
		t.Skip("PyTorch が無いため飛ばす（tools/setup_train_env.sh で入れられます）")
	}
}

// {"責務":{"writeCorpus":"試験用の小さな学習データを作る"},"引数":{"t":"試験の枠"},"戻り値":{"path":"データのパス"}}
func writeCorpus(t *testing.T) string {
	t.Helper()
	return writeFileBytes(t, []byte(strings.Repeat("the quick brown fox jumps over the lazy dog. 猫が好き。\n", 60)))
}

// {"責務":{"writeFileBytes":"任意の内容の学習データを一時フォルダに書き、そのパスを返す（試験の共通の補助）"},
//
//	"処理":["一時フォルダに data.txt を作り、内容を書く"],
//	"引数":{"t":"試験","raw":"書く内容（nil なら空のファイル）"},"戻り値":{"path":"書いたファイルのパス"}}
func writeFileBytes(t *testing.T, raw []byte) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "data.txt")
	if err := os.WriteFile(path, raw, 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

// {"責務":{"TestTrainWritesArtifactForEachArch":"Transformer と LSTM が、成果物（設定・重み・記録）を作り、損失が有限になることを確かめる"}}
func TestTrainWritesArtifactForEachArch(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	for _, arch := range []string{"transformer", "lstm"} {
		t.Run(arch, func(t *testing.T) {
			out := filepath.Join(t.TempDir(), "model")
			in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "arch": arch,
				"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "steps": 20, "batch_size": 4,
				"log_every": 10, "device": "cpu"})
			raw, err := runTrainer(context.Background(), "train", in)
			if err != nil {
				t.Fatalf("学習に失敗: %v", err)
			}
			var res struct {
				ValidLoss float64 `json:"valid_loss"`
				Arch      string  `json:"arch"`
			}
			if err := json.Unmarshal(raw, &res); err != nil {
				t.Fatal(err)
			}
			if res.Arch != arch || math.IsNaN(res.ValidLoss) || res.ValidLoss <= 0 {
				t.Fatalf("結果が正しくない: %+v", res)
			}
			for _, name := range []string{"model.pt", "config.json", "train_log.json"} {
				if _, err := os.Stat(filepath.Join(out, name)); err != nil {
					t.Fatalf("成果物が無い: %s: %v", name, err)
				}
			}
		})
	}
}

// {"責務":{"TestGenerateContinuesPrompt":"学習した成果物から、与えた文の続きが生成されることを確かめる"}}
func TestGenerateContinuesPrompt(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	out := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "steps": 10, "batch_size": 4, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": out, "prompt": "the quick", "max_new_tokens": 12,
		"temperature": 0, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "generate", gen)
	if err != nil {
		t.Fatalf("生成に失敗: %v", err)
	}
	var res struct {
		Text         string `json:"text"`
		Continuation string `json:"continuation"`
	}
	if err := json.Unmarshal(raw, &res); err != nil {
		t.Fatal(err)
	}
	if !strings.HasPrefix(res.Text, "the quick") || res.Continuation == "" {
		t.Fatalf("続きが生成されていない: %+v", res)
	}
}

// {"責務":{"TestInvalidSettingIsInvalidInput":"入力の誤り（d_model が n_head で割り切れない）が INVALID_INPUT として返ることを確かめる"}}
func TestInvalidSettingIsInvalidInput(t *testing.T) {
	requireTorch(t)
	in, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": t.TempDir(),
		"d_model": 10, "n_head": 4, "device": "cpu"})
	_, err := runTrainer(context.Background(), "train", in)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("INVALID_INPUT が返るはず: %v", err)
	}
}

// {"責務":{"TestNonObjectInputIsRejected":"入力が JSON のオブジェクトでなければ、PyTorch を呼ばずに拒否することを確かめる"}}
func TestNonObjectInputIsRejected(t *testing.T) {
	_, err := runTrainer(context.Background(), "train", json.RawMessage(`[1,2]`))
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("INVALID_INPUT が返るはず: %v", err)
	}
}

// {"責務":{"TestMissingPythonIsUnavailable":"Python が起動できない時は PYTHON_UNAVAILABLE を返すことを確かめる（PyTorch を要らない）"}}
func TestMissingPythonIsUnavailable(t *testing.T) {
	t.Setenv("OLL_PYTHON", filepath.Join(t.TempDir(), "no-such-python"))
	_, err := runTrainer(context.Background(), "evaluate", json.RawMessage(`{"model_dir":"a","dataset":"b"}`))
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "PYTHON_UNAVAILABLE" {
		t.Fatalf("PYTHON_UNAVAILABLE が返るはず: %v", err)
	}
}

// {"責務":{"TestLargePromptIsAccepted":"長い prompt（引数の上限を超える大きさ）でも生成が通ることを確かめる（入力は標準入力で渡す）"}}
func TestLargePromptIsAccepted(t *testing.T) {
	requireTorch(t)
	out := filepath.Join(t.TempDir(), "model")
	train, _ := json.Marshal(map[string]any{"dataset": writeCorpus(t), "out_dir": out, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "steps": 5, "batch_size": 4, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", train); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	prompt := strings.Repeat("a", 300*1024)
	gen, _ := json.Marshal(map[string]any{"model_dir": out, "prompt": prompt, "max_new_tokens": 1,
		"temperature": 0, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "generate", gen); err != nil {
		t.Fatalf("長い prompt の生成に失敗: %v", err)
	}
}

// {"責務":{"TestWrongTypeIsInvalidInput":"数や文字列であるべき項目が違う型のとき、INVALID_INPUT を返すことを確かめる"}}
func TestWrongTypeIsInvalidInput(t *testing.T) {
	requireTorch(t)
	cases := map[string]map[string]any{
		"seed は文字列":    {"dataset": writeCorpus(t), "out_dir": t.TempDir(), "seed": "abc", "device": "cpu"},
		"lr は文字列":      {"dataset": writeCorpus(t), "out_dir": t.TempDir(), "lr": "fast", "device": "cpu"},
		"dataset は数":   {"dataset": 3, "out_dir": t.TempDir(), "device": "cpu"},
		"device の綴り違い": {"dataset": writeCorpus(t), "out_dir": t.TempDir(), "device": "gpuu"},
	}
	for name, req := range cases {
		t.Run(name, func(t *testing.T) {
			in, _ := json.Marshal(req)
			_, err := runTrainer(context.Background(), "train", in)
			var coded *modsdk.CodedError
			if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
				t.Fatalf("INVALID_INPUT が返るはず: %v", err)
			}
		})
	}
}

// {"責務":{"TestResumeMatchesFreshRun":"途中から再開した学習が、一度に学習した結果と一致することを確かめる（チェックポイントの状態が完全に戻ることの確認）"}}
func TestResumeMatchesFreshRun(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	base := map[string]any{"dataset": data, "d_model": 16, "n_head": 2, "n_layer": 1, "context": 16,
		"batch_size": 4, "log_every": 10, "device": "cpu", "seed": 3}
	with := func(extra map[string]any, out string) json.RawMessage {
		req := map[string]any{"out_dir": out}
		for k, v := range base {
			req[k] = v
		}
		for k, v := range extra {
			req[k] = v
		}
		in, _ := json.Marshal(req)
		raw, err := runTrainer(context.Background(), "train", in)
		if err != nil {
			t.Fatalf("学習に失敗: %v", err)
		}
		return raw
	}
	valid := func(raw json.RawMessage) float64 {
		var r struct {
			ValidLoss float64 `json:"valid_loss"`
		}
		if err := json.Unmarshal(raw, &r); err != nil {
			t.Fatal(err)
		}
		return r.ValidLoss
	}
	fresh := valid(with(map[string]any{"steps": 40}, filepath.Join(t.TempDir(), "fresh")))
	dir := filepath.Join(t.TempDir(), "resumed")
	with(map[string]any{"steps": 20, "checkpoint_every": 10}, dir)
	resumed := valid(with(map[string]any{"steps": 40, "resume": true, "checkpoint_every": 10}, dir))
	if math.Abs(fresh-resumed) > 1e-6 {
		t.Fatalf("再開の結果が一度の学習と違う: fresh=%v resumed=%v", fresh, resumed)
	}
}

// {"責務":{"TestResumeRejectsOtherStructure":"構造の違うチェックポイントからの再開は、INVALID_INPUT で止まることを確かめる"}}
func TestResumeRejectsOtherStructure(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 20, "checkpoint_every": 10, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	other, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 32, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 40, "resume": true, "device": "cpu"})
	_, err := runTrainer(context.Background(), "train", other)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("INVALID_INPUT が返るはず: %v", err)
	}
}

// 学習条件（lr）が違うチェックポイントからは再開しないことを確かめる
func TestResumeRejectsOtherLearningRate(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 20, "checkpoint_every": 10, "lr": 0.003, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	other, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 40, "resume": true, "lr": 0.001, "device": "cpu"})
	_, err := runTrainer(context.Background(), "train", other)
	var coded *modsdk.CodedError
	if !errors.As(err, &coded) || coded.Code != "INVALID_INPUT" {
		t.Fatalf("lr の違うチェックポイントは INVALID_INPUT になるはず: %v", err)
	}
}

// 新しく学習した時は前のチェックポイントが消え、再開しても混ざらないことを確かめる
func TestFreshRunRemovesStaleCheckpoint(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 20, "checkpoint_every": 10, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	fresh, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 5, "device": "cpu"})
	if _, err := runTrainer(context.Background(), "train", fresh); err != nil {
		t.Fatalf("新規の学習に失敗: %v", err)
	}
	if _, err := os.Stat(filepath.Join(dir, "checkpoint.pt")); !os.IsNotExist(err) {
		t.Fatalf("新規の学習で checkpoint.pt が消えるはず: %v", err)
	}
}
