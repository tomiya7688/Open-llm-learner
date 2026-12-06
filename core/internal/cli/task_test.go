package cli

import (
	"bytes"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"makeTaskProject":"試験用のProjectを作り、段階の入口（flows/a・b）とタスク定義を書く（MODは使わない）"},
//
//	"引数":{"t":"試験の枠","flowB":"段階 second の入口Flowの内容"},"戻り値":{"dir":"Projectのフォルダ"}}
func makeTaskProject(t *testing.T, flowB string) string {
	t.Helper()
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(p.Dir, "flows"), 0o755); err != nil {
		t.Fatal(err)
	}
	passFlow := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`
	if err := os.WriteFile(filepath.Join(p.Dir, "flows", "a.flow.json"), []byte(passFlow), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(p.Dir, "flows", "b.flow.json"), []byte(flowB), 0o644); err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"a": "flows/a.flow.json", "b": "flows/b.flow.json"}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(p.Dir, "tasks"), 0o755); err != nil {
		t.Fatal(err)
	}
	task := `{"format":"open-llm-learner.task","format_version":"1","id":"two",
		"stages":[{"id":"first","entry":"a"},{"id":"second","entry":"b"}]}`
	if err := os.WriteFile(filepath.Join(p.Dir, "tasks", "two.task.json"), []byte(task), 0o644); err != nil {
		t.Fatal(err)
	}
	return p.Dir
}

// {"責務":{"TestRunTaskResumesFromFailedStage":"失敗した段階で止まった保存から --resume で続きを実行でき、成功済みの段階は再実行されないことを確かめる"},
//
//	"処理":["段階 second が失敗するタスクを実行し、保存と失敗を見る","保存があるのに --resume 無しは拒否されることを見る",
//	  "--resume と --input の同時指定は拒否されることを見る","Flowを直してから --resume で続きを実行し、段階 first の記録が増えないことを見る",
//	  "保存が無いのに --resume は拒否されることを見る"]}
func TestRunTaskResumesFromFailedStage(t *testing.T) {
	failB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"g","type":"get","key":"missing"},{"id":"end","type":"end"}],
		"edges":[{"from":"g.value","to":"end.v"}]}`
	passB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`
	dir := makeTaskProject(t, failB)
	in := map[string]any{"text": "hi"}

	var out bytes.Buffer
	err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: in, Timeout: time.Minute}, &out)
	if err == nil || !strings.Contains(err.Error(), "second") {
		t.Fatalf("段階 second の失敗が報告されません: %v", err)
	}
	p, err := project.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	save, ok, err := p.LoadSave("two")
	if err != nil || !ok {
		t.Fatalf("保存がありません: %v", err)
	}
	if save.Stages[0].Status != project.StageSucceeded || save.Stages[1].Status != project.StageFailed || save.Stages[1].Error == "" {
		t.Fatalf("段階の状態が違います: %+v", save.Stages)
	}
	firstRun := save.Stages[0].RunID
	if n := len(mustListRuns(t, dir)); n != 2 {
		t.Fatalf("実行記録は2件のはずです: %d", n)
	}

	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: in, Timeout: time.Minute}, &out); err == nil {
		t.Fatal("保存があるのに --resume 無しで実行できました")
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: in, Resume: true, Timeout: time.Minute}, &out); err == nil {
		t.Fatal("--resume と --input の同時指定が通りました")
	}

	if err := os.WriteFile(filepath.Join(dir, "flows", "b.flow.json"), []byte(passB), 0o644); err != nil {
		t.Fatal(err)
	}
	out.Reset()
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Resume: true, Timeout: time.Minute}, &out); err != nil {
		t.Fatalf("続きの実行に失敗: %v", err)
	}
	if !strings.Contains(out.String(), `"text": "hi"`) {
		t.Fatalf("最後の段階の出力が違います: %s", out.String())
	}
	save, _, _ = p.LoadSave("two")
	if save.Stages[0].RunID != firstRun || save.Stages[1].Status != project.StageSucceeded {
		t.Fatalf("成功済みの段階が再実行されたか、続きが完了していません: %+v", save.Stages)
	}
	if n := len(mustListRuns(t, dir)); n != 3 {
		t.Fatalf("続きで増えた実行記録は1件のはずです: 全%d件", n)
	}
	recs := mustListRuns(t, dir)
	if recs[len(recs)-1].Task != "two" || recs[len(recs)-1].Stage != "second" {
		t.Fatalf("実行記録に段階の情報がありません: %+v", recs[len(recs)-1])
	}

	if err := os.Remove(filepath.Join(dir, "saves", "two.json")); err != nil {
		t.Fatal(err)
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Resume: true, Timeout: time.Minute}, &out); err == nil {
		t.Fatal("保存が無いのに --resume が通りました")
	}
}

// {"責務":{"TestTaskStatusShowsSaveOrNone":"保存が無い時は無いと表示し、ある時は保存のJSONを表示することを確かめる"},
//
//	"処理":["保存が無い状態で表示する","タスクを1回実行して表示すると、段階の状態が出る"]}
func TestTaskStatusShowsSaveOrNone(t *testing.T) {
	passB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`
	dir := makeTaskProject(t, passB)
	var out bytes.Buffer
	if err := TaskStatus(dir, "two", &out); err != nil || !strings.Contains(out.String(), "保存はありません") {
		t.Fatalf("保存が無い時の表示が違います: %v %q", err, out.String())
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: map[string]any{}, Timeout: time.Minute}, &bytes.Buffer{}); err != nil {
		t.Fatal(err)
	}
	out.Reset()
	if err := TaskStatus(dir, "two", &out); err != nil || !strings.Contains(out.String(), `"status": "succeeded"`) {
		t.Fatalf("保存の表示が違います: %v %s", err, out.String())
	}
}

// {"責務":{"TestResetTaskAllowsNewRunAfterChange":"保存を消すと、定義を変えた後も新しい保存から実行でき、実行記録は残ることを確かめる"},
//
//	"処理":["保存の無いタスクを reset しても失敗せず、無いと表示する","一度実行して保存を作り、reset で消す",
//	  "消した後は --resume 無しで新しく実行でき、実行記録が残っていることを見る"]}
func TestResetTaskAllowsNewRunAfterChange(t *testing.T) {
	passB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`
	dir := makeTaskProject(t, passB)
	var out bytes.Buffer
	if err := ResetTask(dir, "two", &out); err != nil || !strings.Contains(out.String(), "消す保存はありません") {
		t.Fatalf("保存が無い時の reset が違います: %v %q", err, out.String())
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: map[string]any{}, Timeout: time.Minute}, &bytes.Buffer{}); err != nil {
		t.Fatal(err)
	}
	before := len(mustListRuns(t, dir))
	out.Reset()
	if err := ResetTask(dir, "two", &out); err != nil || !strings.Contains(out.String(), "保存を履歴へ移しました") {
		t.Fatalf("reset が失敗しました: %v %q", err, out.String())
	}
	if n := len(mustHistory(t, dir)); n != 1 {
		t.Fatalf("履歴に前の保存が残っていません: %d件", n)
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: map[string]any{"text": "again"}, Timeout: time.Minute}, &bytes.Buffer{}); err != nil {
		t.Fatalf("reset の後の新規実行に失敗: %v", err)
	}
	if n := len(mustListRuns(t, dir)); n != before+2 {
		t.Fatalf("実行記録が残っていません: 前%d件・後%d件", before, n)
	}
}

// {"責務":{"TestStageRetryRunsAgainThenFails":"再試行の回数が残っている限り失敗した段階を実行し直し、全部失敗したら試行の回数を残して止まることを確かめる"},
//
//	"処理":["retry 2 の段階 b（常に失敗する）を持つタスクを実行する","段階 a の記録1件と段階 b の3件、計4件になることを見る",
//	  "保存に attempts 3 と failed が残ることを見る","retry が範囲外のタスクは拒否されることを見る"]}
func TestStageRetryRunsAgainThenFails(t *testing.T) {
	failB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"g","type":"get","key":"missing"},{"id":"end","type":"end"}],
		"edges":[{"from":"g.value","to":"end.v"}]}`
	dir := makeTaskProject(t, failB)
	task := `{"format":"open-llm-learner.task","format_version":"1","id":"retry",
		"stages":[{"id":"first","entry":"a"},{"id":"second","entry":"b","retry":2}]}`
	if err := os.WriteFile(filepath.Join(dir, "tasks", "retry.task.json"), []byte(task), 0o644); err != nil {
		t.Fatal(err)
	}
	err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "retry", Input: map[string]any{}, Timeout: time.Minute}, &bytes.Buffer{})
	if err == nil || !strings.Contains(err.Error(), "3 回実行") {
		t.Fatalf("再試行の後の失敗が報告されません: %v", err)
	}
	if n := len(mustListRuns(t, dir)); n != 4 {
		t.Fatalf("実行記録は 段階 a の1件と段階 b の3件、計4件のはずです: %d件", n)
	}
	p, err := project.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	save, ok, err := p.LoadSave("retry")
	if err != nil || !ok {
		t.Fatalf("保存がありません: %v", err)
	}
	if save.Stages[1].Status != project.StageFailed || save.Stages[1].Attempts != 3 {
		t.Fatalf("試行の回数と状態が違います: %+v", save.Stages[1])
	}

	bad := strings.Replace(task, `"retry":2`, `"retry":9`, 1)
	if err := os.WriteFile(filepath.Join(dir, "tasks", "retry.task.json"), []byte(bad), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := ResetTask(dir, "retry", &bytes.Buffer{}); err != nil {
		t.Fatal(err)
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "retry", Input: map[string]any{}, Timeout: time.Minute}, &bytes.Buffer{}); !errors.Is(err, project.ErrInvalid) {
		t.Fatalf("範囲外の再試行が拒否されません: %v", err)
	}
}

// {"責務":{"TestStageUseSelectsEarlierOutputs":"use で指定した前の段階の出力だけが次の段階に渡り、後や自分の段階を指す use は拒否されることを確かめる"},
//
//	"処理":["段階 one の出力を、段階 two だけが use で受け取る（stages の中身を end に出す）","use に後の段階を書いたタスクは読込で拒否される"]}
func TestStageUseSelectsEarlierOutputs(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	p, err := project.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	// stages をそのまま返す Flow（段階 two の入口）
	if err := os.WriteFile(filepath.Join(dir, "flows", "c.flow.json"), []byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.stages","to":"end.v"}]}`), 0o644); err != nil {
		t.Fatal(err)
	}
	p.Entrypoints["c"] = "flows/c.flow.json"
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	task := `{"format":"open-llm-learner.task","format_version":"1","id":"use",
		"stages":[{"id":"one","entry":"a"},{"id":"two","entry":"c","use":["one"]}]}`
	if err := os.WriteFile(filepath.Join(dir, "tasks", "use.task.json"), []byte(task), 0o644); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "use", Input: map[string]any{"text": "hi"}, Timeout: time.Minute}, &out); err != nil {
		t.Fatalf("use のあるタスクが失敗: %v", err)
	}
	if !strings.Contains(out.String(), `"one"`) {
		t.Fatalf("段階 one の出力が渡っていません: %s", out.String())
	}

	later := `{"format":"open-llm-learner.task","format_version":"1","id":"bad",
		"stages":[{"id":"one","entry":"a","use":["two"]},{"id":"two","entry":"a"}]}`
	if err := os.WriteFile(filepath.Join(dir, "tasks", "bad.task.json"), []byte(later), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := p.LoadTask("bad"); !errors.Is(err, project.ErrInvalid) {
		t.Fatalf("後の段階を指す use が拒否されません: %v", err)
	}
	self := strings.Replace(later, `"use":["two"]`, `"use":["one"]`, 1)
	if err := os.WriteFile(filepath.Join(dir, "tasks", "bad.task.json"), []byte(self), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := p.LoadTask("bad"); !errors.Is(err, project.ErrInvalid) {
		t.Fatalf("自分を指す use が拒否されません: %v", err)
	}
}

// {"責務":{"TestResumeRejectsChangedUse":"保存の後に use を変えたタスクは、--resume でも拒否されることを確かめる"},
//
//	"処理":["use 付きのタスクを実行して保存を作る","use を外したタスクに直して --resume で実行し、段階の定義の違いで拒否されることを見る"]}
func TestResumeRejectsChangedUse(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	withUse := `{"format":"open-llm-learner.task","format_version":"1","id":"two",
		"stages":[{"id":"first","entry":"a"},{"id":"second","entry":"b","use":["first"]}]}`
	if err := os.WriteFile(filepath.Join(dir, "tasks", "two.task.json"), []byte(withUse), 0o644); err != nil {
		t.Fatal(err)
	}
	in := map[string]any{"text": "hi"}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: in, Timeout: time.Minute}, &bytes.Buffer{}); err != nil {
		t.Fatal(err)
	}
	withoutUse := `{"format":"open-llm-learner.task","format_version":"1","id":"two",
		"stages":[{"id":"first","entry":"a"},{"id":"second","entry":"b"}]}`
	if err := os.WriteFile(filepath.Join(dir, "tasks", "two.task.json"), []byte(withoutUse), 0o644); err != nil {
		t.Fatal(err)
	}
	err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Resume: true, Timeout: time.Minute}, &bytes.Buffer{})
	if err == nil || !strings.Contains(err.Error(), "定義と違います") {
		t.Fatalf("use の変更後の再開が拒否されません: %v", err)
	}
}

// {"責務":{"mustHistory":"saves/history の保存の一覧を返す（無ければ空）"},
//
//	"引数":{"t":"試験の枠","dir":"Projectのフォルダ"},"戻り値":{"files":"履歴のファイル名"}}
func mustHistory(t *testing.T, dir string) []string {
	t.Helper()
	entries, err := os.ReadDir(filepath.Join(dir, "saves", "history"))
	if os.IsNotExist(err) {
		return nil
	}
	if err != nil {
		t.Fatal(err)
	}
	var names []string
	for _, e := range entries {
		names = append(names, e.Name())
	}
	return names
}

// {"責務":{"writeTaskFile":"タスク定義を tasks/<id>.task.json に書く（試験用）"},
//
//	"引数":{"t":"試験の枠","dir":"Projectのフォルダ","id":"タスクの識別子","body":"タスク定義のJSON"}}
func writeTaskFile(t *testing.T, dir, id, body string) {
	t.Helper()
	if err := os.WriteFile(filepath.Join(dir, "tasks", id+".task.json"), []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
}

// {"責務":{"TestParallelStagesRespectUseAndKeepOrder":"use で依存を決めた段階を並列に（同時数2で）実行し、各段階が use の出力だけを受け取ることを確かめる"},
//
//	"処理":["root → left・right（どちらも root を use）→ join（left と right だけを use）を、同時数2で実行する",
//	  "全段階が成功し、実行記録が4件できること","join の出力に left と right だけが入り、root は入らないことを見る"]}
func TestParallelStagesRespectUseAndKeepOrder(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	if err := os.WriteFile(filepath.Join(dir, "flows", "c.flow.json"), []byte(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.stages","to":"end.v"}]}`), 0o644); err != nil {
		t.Fatal(err)
	}
	p, err := project.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	p.Entrypoints["c"] = "flows/c.flow.json"
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	writeTaskFile(t, dir, "fan", `{"format":"open-llm-learner.task","format_version":"1","id":"fan",
		"stages":[{"id":"root","entry":"a"},{"id":"left","entry":"a","use":["root"]},
		{"id":"right","entry":"a","use":["root"]},{"id":"join","entry":"c","use":["left","right"]}]}`)
	var out bytes.Buffer
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "fan", Input: map[string]any{"text": "hi"}, Timeout: time.Minute, Parallel: 2}, &out); err != nil {
		t.Fatalf("並列の実行に失敗: %v", err)
	}
	if n := len(mustListRuns(t, dir)); n != 4 {
		t.Fatalf("実行記録は4件のはずです: %d件", n)
	}
	got := out.String()
	if !strings.Contains(got, `"left"`) || !strings.Contains(got, `"right"`) || strings.Contains(got, `"root"`) {
		t.Fatalf("join が use の段階だけを受け取っていません: %s", got)
	}
}

// {"責務":{"TestParallelFailureKeepsFinishedBranch":"並列の一方が失敗しても、もう一方の成功は保存に残り、再開では失敗した段階だけが実行されることを確かめる"},
//
//	"処理":["root → left（失敗する）・right（成功する）を実行して失敗させる","保存で right が succeeded、left が failed になることを見る",
//	  "left を直して --resume すると、right の実行記録が増えず、left だけが実行されることを見る"]}
func TestParallelFailureKeepsFinishedBranch(t *testing.T) {
	failB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"g","type":"get","key":"missing"},{"id":"end","type":"end"}],
		"edges":[{"from":"g.value","to":"end.v"}]}`
	passB := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`
	dir := makeTaskProject(t, failB)
	writeTaskFile(t, dir, "fan", `{"format":"open-llm-learner.task","format_version":"1","id":"fan",
		"stages":[{"id":"root","entry":"a"},{"id":"left","entry":"b","use":["root"]},{"id":"right","entry":"a","use":["root"]}]}`)
	in := map[string]any{"text": "hi"}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "fan", Input: in, Timeout: time.Minute, Parallel: 2}, &bytes.Buffer{}); err == nil || !strings.Contains(err.Error(), "left") {
		t.Fatalf("段階 left の失敗が報告されません: %v", err)
	}
	p, err := project.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	save, _, _ := p.LoadSave("fan")
	if save.Stages[2].Status != project.StageSucceeded || save.Stages[1].Status != project.StageFailed {
		t.Fatalf("並列の枝の状態が違います: %+v", save.Stages)
	}
	rightRun := save.Stages[2].RunID
	if err := os.WriteFile(filepath.Join(dir, "flows", "b.flow.json"), []byte(passB), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "fan", Resume: true, Timeout: time.Minute, Parallel: 2}, &bytes.Buffer{}); err != nil {
		t.Fatalf("続きの実行に失敗: %v", err)
	}
	save, _, _ = p.LoadSave("fan")
	if save.Stages[2].RunID != rightRun {
		t.Fatalf("成功済みの枝が再実行されました")
	}
	if n := len(mustListRuns(t, dir)); n != 4 {
		t.Fatalf("続きで増えた記録は left の1件のはずです: 全%d件", n)
	}
}

// {"責務":{"TestDefaultTimeoutWhenUnset":"制限時間が0の指定でも即座に期限切れにならず、タスクが実行できることを確かめる"},
//
//	"処理":["Timeout を 0 にして段階を1つ実行し、失敗せず完了することを見る"]}
func TestDefaultTimeoutWhenUnset(t *testing.T) {
	dir := makeTaskProject(t, `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.input","to":"end.v"}]}`)
	if err := RunTask(TaskOptions{ProjectDir: dir, TaskID: "two", Input: map[string]any{}}, &bytes.Buffer{}); err != nil {
		t.Fatalf("制限時間0で失敗しました: %v", err)
	}
}
