package main

import (
	"context"
	"testing"
)

// {"責務":{"TestStderrToCodeTable":"Python の標準エラーの内容から、MOD が返す符号（INVALID_INPUT・PYTHON_UNAVAILABLE・TRAIN_FAILED）の対応を表で確かめる"},
//
//	"処理":["偽の Python に標準エラーを出させ、符号が表どおりになることを確かめる"]}
func TestStderrToCodeTable(t *testing.T) {
	cases := []struct {
		name   string
		stderr string
		exit   int
		code   string
	}{
		{"利用者の入力の誤り（最後の行）", "InputError: dataset が空です", 1, "INVALID_INPUT"},
		{"トレースバックの後の入力の誤り", "Traceback (most recent call last):\nInputError: 形が違います", 1, "INVALID_INPUT"},
		{"torch が無い", "No module named 'torch'", 1, "PYTHON_UNAVAILABLE"},
		{"torch 以外の部品が無い", "No module named 'numpy'", 1, "TRAIN_FAILED"},
		{"計算の失敗", "RuntimeError: out of memory", 1, "TRAIN_FAILED"},
		{"標準エラーが空で終了", "", 1, "TRAIN_FAILED"},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			fakePython(t, c.stderr, c.exit)
			_, err := runTrainer(context.Background(), "train", lstmTrainInput("unused", t.TempDir(), nil))
			if err == nil {
				t.Fatalf("%s の失敗が成功になった", c.name)
			}
			requireCode(t, err, c.code)
		})
	}
}
