//go:build unix

package mod

import (
	"os/exec"
	"syscall"
)

// {"責務":{"setProcessGroup":"MODを新しいプロセスグループで起動し、子孫をまとめて止められるようにする"},
//
//	"引数":{"cmd":"起動前のコマンド"},"副作用":"cmd のSysProcAttrにプロセスグループの設定を入れる"}
func setProcessGroup(cmd *exec.Cmd) {
	cmd.SysProcAttr = &syscall.SysProcAttr{Setpgid: true}
}

// {"責務":{"killGroup":"MODのプロセスグループ全体（子孫を含む）を強制終了する"},
//
//	"処理":["グループ全体へ SIGKILL を送る","グループが使えない時は、本体だけを止める"],
//	"引数":{"cmd":"起動済みのコマンド"},"副作用":"プロセスを終了させる"}
func killGroup(cmd *exec.Cmd) {
	if cmd.Process == nil {
		return
	}
	if err := syscall.Kill(-cmd.Process.Pid, syscall.SIGKILL); err != nil {
		_ = cmd.Process.Kill()
	}
}
