//go:build !unix

package mod

import "os/exec"

// {"責務":{"setProcessGroup":"Unix以外では、プロセスグループの設定を行わない（何もしない）"},"引数":{"cmd":"起動前のコマンド"}}
func setProcessGroup(cmd *exec.Cmd) {}

// {"責務":{"killGroup":"Unix以外では、MODの本体だけを強制終了する"},"引数":{"cmd":"起動済みのコマンド"}}
func killGroup(cmd *exec.Cmd) {
	if cmd.Process != nil {
		_ = cmd.Process.Kill()
	}
}
