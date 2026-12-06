package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"TestTaskPlanShowsWaves":"oll task plan が、use に従って段階の波を実行せずに出すことを確かめる"},
//
//	"処理":["root → left・right → join（use で依存を決める）の定義を書く","波が「root」「left, right」「join」の3つになることを見る",
//	  "ファイルが増えない（実行していない）ことを見る"]}
func TestTaskPlanShowsWaves(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	writeTaskFile(t, dir, "fan", `{"format":"open-llm-learner.task","format_version":"1","id":"fan",
		"stages":[{"id":"root","entry":"a"},{"id":"left","entry":"a","use":["root"]},
		{"id":"right","entry":"a","use":["root"]},{"id":"join","entry":"a","use":["left","right"]}]}`)
	var out bytes.Buffer
	if err := TaskPlan(dir, "fan", &out); err != nil {
		t.Fatal(err)
	}
	want := "波 1: root\n波 2: left, right\n波 3: join\n"
	if out.String() != want {
		t.Fatalf("波の表示が違います:\n%s", out.String())
	}
	if _, err := os.Stat(filepath.Join(dir, "saves", "fan.json")); err == nil {
		t.Fatal("plan が保存を作りました（実行していないはず）")
	}
	if _, err := os.Stat(filepath.Join(dir, "runs")); err == nil {
		t.Fatal("plan が実行記録のフォルダを作りました（実行していないはず）")
	}
	if strings.Contains(out.String(), "実行する段階はありません") {
		t.Fatal("実行する段階があるのに無いと出ました")
	}
}
