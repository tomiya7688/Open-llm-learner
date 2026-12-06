//go:build unix

package mod

import (
	"bufio"
	"os"
	"os/exec"
	"strconv"
	"strings"
	"syscall"
	"testing"
	"time"
)

// {"責務":{"TestKillGroupStopsGrandchildren":"MODが起こした子プロセスが、グループの強制終了で一緒に止まることを確かめる"},
//
//	"処理":["sh が長く動く子プロセスを起こす（グループで起動）","子のpidを読む","グループを強制終了し、子が止まったことを見る"]}
func TestKillGroupStopsGrandchildren(t *testing.T) {
	cmd := exec.Command("sh", "-c", "tail -f /dev/null & echo $!; wait")
	setProcessGroup(cmd)
	stdout, err := cmd.StdoutPipe()
	if err != nil {
		t.Fatal(err)
	}
	if err := cmd.Start(); err != nil {
		t.Fatal(err)
	}
	line, err := bufio.NewReader(stdout).ReadString('\n')
	if err != nil {
		t.Fatal(err)
	}
	child, err := strconv.Atoi(strings.TrimSpace(line))
	if err != nil {
		t.Fatalf("子のpidが読めません: %q", line)
	}
	killGroup(cmd)
	_ = cmd.Wait()
	deadline := time.Now().Add(3 * time.Second)
	for !childStopped(child) {
		if time.Now().After(deadline) {
			t.Fatalf("子プロセス %d が止まりません", child)
		}
		time.Sleep(20 * time.Millisecond)
	}
}

// {"責務":{"childStopped":"プロセスが終わっている（存在しない、またはゾンビ）かを返す"},
//
//	"処理":["存在しなければ終わっている","/proc があれば状態が Z（ゾンビ）かを見る"],
//	"引数":{"pid":"調べるプロセス"},"戻り値":{"ok":"終わっているか"}}
func childStopped(pid int) bool {
	if err := syscall.Kill(pid, 0); err == syscall.ESRCH {
		return true
	}
	data, err := os.ReadFile("/proc/" + strconv.Itoa(pid) + "/stat")
	if err != nil {
		return false
	}
	return strings.Contains(string(data), ") Z ")
}
