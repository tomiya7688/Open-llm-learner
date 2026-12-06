package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// {"責務":{"TestTaskHistoryListsResetSaves":"reset で移した前の保存が、タスクごとに新しい順で出ることを確かめる"},
//
//	"処理":["タスク two を実行して reset を2回行い、履歴が2件できること","別のタスクの履歴は混ざらないこと",
//	  "履歴が無い時は「履歴はありません」と出すこと"]}
func TestTaskHistoryListsResetSaves(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	var out bytes.Buffer
	if err := TaskHistory(dir, "two", &out); err != nil || !strings.Contains(out.String(), "履歴はありません") {
		t.Fatalf("履歴が無い時の表示が違います: %v %s", err, out.String())
	}
	for i := 0; i < 2; i++ {
		if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: map[string]any{}, Timeout: time.Minute}, &bytes.Buffer{}); err != nil {
			t.Fatal(err)
		}
		if err := ResetTask(dir, "two", &bytes.Buffer{}); err != nil {
			t.Fatal(err)
		}
	}
	// 別のタスクの履歴が混ざらないように、名前だけ似た履歴を置く。
	if err := os.WriteFile(filepath.Join(dir, "saves", "history", "two-other-20000101-000000.000.json"), []byte("{}"), 0o644); err != nil {
		t.Fatal(err)
	}
	out.Reset()
	if err := TaskHistory(dir, "two", &out); err != nil {
		t.Fatal(err)
	}
	lines := strings.Split(strings.TrimSpace(out.String()), "\n")
	if len(lines) != 2 {
		t.Fatalf("履歴は2件のはずです: %v", lines)
	}
	if strings.Contains(out.String(), "two-other") {
		t.Fatalf("別のタスクの履歴が混ざっています: %s", out.String())
	}
	if lines[0] <= lines[1] {
		t.Fatalf("新しい順になっていません: %v", lines)
	}
}
