package main

import (
	"path/filepath"
	"testing"
)

// {"責務":{"TestRunControlCommandRouting":"pause・resume の振り分けで、引数の誤りは 2、実行の失敗は 1 になることを表形式で確かめる"},
//
//	"処理":["誤った引数（Projectの欠落・未知のフラグ・0以下の制限時間・未知の副命令）を並べ、終了コード 2 になることを確かめる",
//	  "正しい引数でも Project が無い時は、引数の誤りではなく実行の失敗（1）になることを確かめる"],
//	"引数":{"t":"試験の枠"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダだけ（存在しないProjectを指す）"}}
func TestRunControlCommandRouting(t *testing.T) {
	missing := filepath.Join(t.TempDir(), "no-such-project")
	cases := []struct {
		name string
		cmd  string
		args []string
		want int
	}{
		{"pause でProjectが無い", "pause", []string{}, 2},
		{"resume で位置引数が多い", "resume", []string{"a", "b"}, 2},
		{"pause で未知のフラグ", "pause", []string{"--nope", missing}, 2},
		{"resume で制限時間が0", "resume", []string{"--timeout", "0", missing}, 2},
		{"未知の副命令", "stop", []string{missing}, 2},
		{"pause は正しいが Project が無い（実行の失敗）", "pause", []string{missing}, 1},
		{"resume は正しいが Project が無い（実行の失敗）", "resume", []string{"--pause-file", "/x/p.flag", missing}, 1},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := runControlCommand(c.cmd, c.args); got != c.want {
				t.Errorf("終了コード = %d, want %d", got, c.want)
			}
		})
	}
}
