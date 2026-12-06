package mcpserver

import (
	"strings"
	"testing"
)

// {"責務":{"TestTaskToolsRequireArguments":"oll_task_list と oll_task_plan が、必須の引数が無い時に誤りを返すことを確かめる"},
//
//	"処理":["project を渡さずに一覧を呼び、誤りになること","task を渡さずに波を呼び、誤りになること"]}
func TestTaskToolsRequireArguments(t *testing.T) {
	if _, err := runTaskList(map[string]any{}); err == nil || !strings.Contains(err.Error(), "project") {
		t.Fatalf("project が無いのに一覧が通りました: %v", err)
	}
	if _, err := runTaskPlan(map[string]any{"project": "."}); err == nil || !strings.Contains(err.Error(), "task") {
		t.Fatalf("task が無いのに波が通りました: %v", err)
	}
}
