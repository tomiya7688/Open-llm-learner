package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestCheckProjectChecksTasks":"oll check が、タスクの定義も検査し、壊れた定義は名前を付けて誤りにすることを確かめる"},
//
//	"処理":["正しいタスクを1つ持つProjectを検査し、タスクが OK と出ること",
//	  "use が後の段階を指す定義を置くと、タスクの名前を付けて誤りになること"]}
func TestCheckProjectChecksTasks(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	var out bytes.Buffer
	if err := CheckProject(dir, &out); err != nil || !strings.Contains(out.String(), "タスク two: OK") {
		t.Fatalf("正しいタスクが OK になりません: %v %s", err, out.String())
	}
	bad := `{"format":"open-llm-learner.task","format_version":"1","id":"bad",
		"stages":[{"id":"one","entry":"a","use":["two"]},{"id":"two","entry":"a"}]}`
	if err := os.WriteFile(filepath.Join(dir, "tasks", "bad.task.json"), []byte(bad), 0o644); err != nil {
		t.Fatal(err)
	}
	err := CheckProject(dir, &bytes.Buffer{})
	if err == nil || !strings.Contains(err.Error(), `タスク "bad"`) {
		t.Fatalf("壊れたタスクが誤りになりません: %v", err)
	}
}
