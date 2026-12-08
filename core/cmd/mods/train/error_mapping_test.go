package main

import (
	"context"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"fakePython":"終了時の出力と終了コードを決めた偽の Python を作り、OLL_PYTHON に指定する補助"},
//
//	"処理":["標準エラーへ指定の文を出し、指定の終了コードで終わるシェルスクリプトを作る","OLL_PYTHON に渡す"],
//	"引数":{"t":"試験","stderr":"標準エラーへ出す文","exit":"終了コード"},"戻り値":"偽の Python のパス（str）"}
func fakePython(t *testing.T, stderr string, exit int) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "fake-python")
	script := "#!/bin/sh\ncat > /dev/null\n"
	if stderr != "" {
		script += "echo \"" + stderr + "\" 1>&2\n"
	}
	script += "exit " + string(rune('0'+exit)) + "\n"
	if err := os.WriteFile(path, []byte(script), 0o755); err != nil {
		t.Fatal(err)
	}
	t.Setenv("OLL_PYTHON", path)
	return path
}

// {"責務":{"TestInputErrorLineIsInvalidInput":"Python が InputError を出して終わった時、INVALID_INPUT として返すことを確かめる"},
//
//	"処理":["InputError の行を出す偽の Python で動かし、符号と案内の文を確かめる"]}
func TestInputErrorLineIsInvalidInput(t *testing.T) {
	fakePython(t, "InputError: lr は正の数にしてください", 1)
	_, err := runTrainer(context.Background(), "train", []byte(`{"dataset":"x"}`))
	requireCode(t, err, "INVALID_INPUT")
	if !strings.Contains(err.Error(), "lr は正の数にしてください") {
		t.Fatalf("案内の文が返らない: %v", err)
	}
}

// {"責務":{"TestMissingTorchIsUnavailable":"PyTorch が無い時は PYTHON_UNAVAILABLE になり、セットアップの案内が付くことを確かめる"},
//
//	"処理":["torch が無いと出す偽の Python で動かし、符号と案内を確かめる"]}
func TestMissingTorchIsUnavailable(t *testing.T) {
	fakePython(t, "ModuleNotFoundError: No module named 'torch'", 1)
	_, err := runTrainer(context.Background(), "train", []byte(`{"dataset":"x"}`))
	requireCode(t, err, "PYTHON_UNAVAILABLE")
	if !strings.Contains(err.Error(), "setup_train_env.sh") {
		t.Fatalf("セットアップの案内が無い: %v", err)
	}
}

// {"責務":{"TestUnexpectedFailureIsTrainFailed":"想定外の失敗は TRAIN_FAILED になり、Python の最後の行を理由として返すことを確かめる"},
//
//	"処理":["想定外の文を出して失敗する偽の Python で動かし、符号と理由を確かめる"]}
func TestUnexpectedFailureIsTrainFailed(t *testing.T) {
	fakePython(t, "RuntimeError: out of memory", 1)
	_, err := runTrainer(context.Background(), "train", []byte(`{"dataset":"x"}`))
	requireCode(t, err, "TRAIN_FAILED")
	if !strings.Contains(err.Error(), "out of memory") {
		t.Fatalf("理由が返らない: %v", err)
	}
}

// {"責務":{"TestEmptyResultIsTrainFailed":"成功して終わったのに結果が無い時は TRAIN_FAILED になることを確かめる"},
//
//	"処理":["何も出さずに成功する偽の Python で動かし、符号を確かめる"]}
func TestEmptyResultIsTrainFailed(t *testing.T) {
	fakePython(t, "", 0)
	_, err := runTrainer(context.Background(), "train", []byte(`{"dataset":"x"}`))
	requireCode(t, err, "TRAIN_FAILED")
}
