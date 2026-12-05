package cli

import (
	"bytes"
	"encoding/json"
	"errors"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"buildMod":"参照用MODをビルドし、mod.json と一緒にパッケージのフォルダへ置く"},
//
//	"処理":["リポジトリのmods/<id>/mod.jsonを写す","cmd/mods/<pkg> をビルドして bin/<bin> へ置く"],
//	"引数":{"t":"試験の枠","dst":"パッケージを置くフォルダ","id":"MODのid","pkg":"cmd内のフォルダ名","bin":"実行ファイル名"}}
func buildMod(t *testing.T, dst, id, pkg, bin string) {
	t.Helper()
	root, err := filepath.Abs(filepath.Join("..", ".."))
	if err != nil {
		t.Fatal(err)
	}
	repo := filepath.Join(root, "..")
	dir := filepath.Join(dst, id)
	if err := os.MkdirAll(filepath.Join(dir, "bin"), 0o755); err != nil {
		t.Fatal(err)
	}
	manifest, err := os.ReadFile(filepath.Join(repo, "mods", id, "mod.json"))
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "mod.json"), manifest, 0o644); err != nil {
		t.Fatal(err)
	}
	build := exec.Command("go", "build", "-o", filepath.Join(dir, "bin", bin), "./cmd/mods/"+pkg)
	build.Dir = root
	if msg, err := build.CombinedOutput(); err != nil {
		t.Fatalf("MODのビルドに失敗: %v\n%s", err, msg)
	}
}

// {"責務":{"makeProject":"試験用のProjectを作る（MODを packages/mods に置き、入口のFlowと能力を書く）"},
//
//	"引数":{"t":"試験の枠","flowBody":"入口のFlowの内容","caps":"能力名 → 束縛","mods":"project.json の mods"},
//	"戻り値":{"dir":"Projectのフォルダ"}}
func makeProject(t *testing.T, flowBody string, caps map[string]project.Binding, mods []project.ModRef, builds ...[3]string) string {
	t.Helper()
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	modsDir := filepath.Join(p.Dir, "packages", "mods")
	if err := os.MkdirAll(modsDir, 0o755); err != nil {
		t.Fatal(err)
	}
	for _, b := range builds {
		buildMod(t, modsDir, b[0], b[1], b[2])
	}
	if err := os.MkdirAll(filepath.Join(p.Dir, "flows"), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(p.Dir, "flows", "main.flow.json"), []byte(flowBody), 0o644); err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"default": "flows/main.flow.json"}
	p.Capabilities = caps
	p.Mods = mods
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	return p.Dir
}

// {"責務":{"TestRunProjectByCapability":"能力名で指定したMODが、プロジェクトの束縛を通って動くことを確かめる"},
//
//	"処理":["能力 text.upper を束縛したProjectを作る","oll run 相当で実行する","大文字の結果が出力されることを見る"]}
func TestRunProjectByCapability(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	flowBody := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"up","type":"mod","capability":"text.upper"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.text","to":"up.text"},{"from":"up.text","to":"end.text"}]}`
	dir := makeProject(t, flowBody,
		map[string]project.Binding{"text.upper": {Mod: "official.text", Action: "upper"}},
		[]project.ModRef{{ID: "official.text", Version: "0.1.0"}},
		[3]string{"official.text", "text", "text-mod"})

	var out bytes.Buffer
	opts := RunOptions{ProjectDir: dir, Entry: "default", Input: map[string]any{"text": "abc"}, Timeout: time.Minute}
	if err := RunProject(opts, &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), `"text": "ABC"`) {
		t.Fatalf("出力が違います: %s", out.String())
	}
}

// {"責務":{"TestRunProjectNeedsGrantedPermission":"権限が宣言・付与されていない時は拒否され、付与されると動くことを確かめる"},
//
//	"処理":["権限を付与しないProjectを実行し、PERMISSION_DENIED になることを見る","権限を付与したProjectで実行し、本文が出ることを見る"]}
func TestRunProjectNeedsGrantedPermission(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	flowBody := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"read","type":"mod","capability":"filesystem.read_text"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.path","to":"read.path"},{"from":"read.text","to":"end.text"}]}`
	caps := map[string]project.Binding{"filesystem.read_text": {Mod: "official.file", Action: "read_text"}}
	src := filepath.Join(t.TempDir(), "note.txt")
	if err := os.WriteFile(src, []byte("hello"), 0o644); err != nil {
		t.Fatal(err)
	}
	opts := func(dir string) RunOptions {
		return RunOptions{ProjectDir: dir, Entry: "default", Input: map[string]any{"path": src}, Timeout: time.Minute}
	}

	denied := makeProject(t, flowBody, caps, []project.ModRef{{ID: "official.file", Version: "0.1.0"}},
		[3]string{"official.file", "file", "file-mod"})
	var modErr *mod.Error
	if err := RunProject(opts(denied), &bytes.Buffer{}); !errors.As(err, &modErr) || modErr.Code != permission.CodeDenied {
		t.Fatalf("権限が無いのに通りました: %v", err)
	}

	granted := makeProject(t, flowBody, caps,
		[]project.ModRef{{ID: "official.file", Version: "0.1.0", Permissions: []string{"host.filesystem.read"}}},
		[3]string{"official.file", "file", "file-mod"})
	var out bytes.Buffer
	if err := RunProject(opts(granted), &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), `"hello"`) {
		t.Fatalf("出力が違います: %s", out.String())
	}
}

// {"責務":{"TestParseRunArgs":"引数の読み取りと、誤りの検出を確かめる"},
//
//	"処理":["既定値と指定の両方を読む","Projectの指定が無い・入力のJSONが壊れている場合は誤りにする"]}
func TestParseRunArgs(t *testing.T) {
	opts, err := ParseRunArgs([]string{"--entry", "train", "--input", `{"a":1}`, "./proj"}, &bytes.Buffer{})
	if err != nil {
		t.Fatal(err)
	}
	if opts.Entry != "train" || opts.ProjectDir != "./proj" || opts.Input["a"] != float64(1) {
		t.Fatalf("読み取りが違います: %+v", opts)
	}
	if _, err := ParseRunArgs([]string{}, &bytes.Buffer{}); err == nil {
		t.Fatal("Projectの指定が無いのに通りました")
	}
	if _, err := ParseRunArgs([]string{"--input", "{x", "./proj"}, &bytes.Buffer{}); err == nil {
		t.Fatal("壊れた入力を拒否すべきです")
	}
}

// {"責務":{"TestRunProjectCapabilityDefaults":"Projectの能力の既定値が呼出の入力に足され、呼出の入力が優先されることを確かめる"},
//
//	"処理":["既定の text を持つ能力を束縛し、入力を省いて実行する（既定値が使われる）","入力に text を書いて実行する（入力が優先される）"]}
func TestRunProjectCapabilityDefaults(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	flowBody := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"up","type":"mod","capability":"text.upper"},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.text","to":"up.text"},{"from":"up.text","to":"end.text"}]}`
	caps := map[string]project.Binding{"text.upper": {
		Mod: "official.text", Action: "upper", Defaults: map[string]any{"text": "xyz"},
	}}
	dir := makeProject(t, flowBody, caps, []project.ModRef{{ID: "official.text", Version: "0.1.0"}},
		[3]string{"official.text", "text", "text-mod"})

	var out bytes.Buffer
	if err := RunProject(RunOptions{ProjectDir: dir, Entry: "default", Input: map[string]any{}, Timeout: time.Minute}, &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), `"text": "XYZ"`) {
		t.Fatalf("既定値が使われていません: %s", out.String())
	}

	out.Reset()
	if err := RunProject(RunOptions{ProjectDir: dir, Entry: "default", Input: map[string]any{"text": "abc"}, Timeout: time.Minute}, &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), `"text": "ABC"`) {
		t.Fatalf("入力が優先されていません: %s", out.String())
	}
}

// {"責務":{"TestRunProjectWritesRunRecord":"成功と失敗のどちらの実行も、runs/ に1件の記録を残すことを確かめる"},
//
//	"処理":["MODを使わない成功のFlowを実行し、状態 succeeded の記録が1件あることを見る",
//	  "未設定の状態を読む失敗のFlowを実行し、状態 failed の記録が残り、誤りが返ることを見る"]}
func TestRunProjectWritesRunRecord(t *testing.T) {
	okFlow := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.text","to":"end.text"}]}`
	dir := makeProject(t, okFlow, nil, nil)
	var out bytes.Buffer
	if err := RunProject(RunOptions{ProjectDir: dir, Entry: "default", Input: map[string]any{"text": "hi"},
		Timeout: time.Minute}, &out); err != nil {
		t.Fatal(err)
	}
	checkRunRecords(t, dir, "succeeded")

	failFlow := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"g","type":"get","key":"missing"},{"id":"end","type":"end"}],
		"edges":[{"from":"g.value","to":"end.v"}]}`
	dir2 := makeProject(t, failFlow, nil, nil)
	err := RunProject(RunOptions{ProjectDir: dir2, Entry: "default", Input: map[string]any{}, Timeout: time.Minute}, &out)
	if err == nil {
		t.Fatal("状態が無いのに成功しました")
	}
	checkRunRecords(t, dir2, "failed")
	recs := mustListRuns(t, dir2)
	if recs[0].NodeErrors["g"] == "" || recs[0].NodeTimes["start"].Started.IsZero() {
		t.Fatalf("ノードの時刻・エラーが記録されていません: %+v", recs[0])
	}
	if _, ok := recs[0].NodeTimes["end"]; ok {
		t.Fatal("実行しなかったendの時刻が記録されています")
	}
}

// {"責務":{"mustListRuns":"Projectの実行記録を読み、失敗したら試験を止める"},"引数":{"t":"試験","dir":"Projectのフォルダ"},"戻り値":{"recs":"実行記録の一覧"}}
func mustListRuns(t *testing.T, dir string) []project.RunRecord {
	t.Helper()
	p, err := project.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	recs, err := project.ListRuns(p)
	if err != nil || len(recs) == 0 {
		t.Fatalf("実行記録を読めません: %v", err)
	}
	return recs
}

// {"責務":{"checkRunRecords":"runs/ に1件の実行記録があり、その状態が期待どおりかを確かめる"},
//
//	"引数":{"t":"試験","dir":"Projectのフォルダ","want":"期待する状態"}}
func checkRunRecords(t *testing.T, dir, want string) {
	t.Helper()
	entries, err := os.ReadDir(filepath.Join(dir, "runs"))
	if err != nil {
		t.Fatal(err)
	}
	if len(entries) != 1 {
		t.Fatalf("実行記録は1件のはずです: %d", len(entries))
	}
	data, err := os.ReadFile(filepath.Join(dir, "runs", entries[0].Name()))
	if err != nil {
		t.Fatal(err)
	}
	var rec project.RunRecord
	if err := json.Unmarshal(data, &rec); err != nil {
		t.Fatal(err)
	}
	if rec.Kind != project.KindFlow {
		t.Fatalf("Flowの記録の種類が違います: %q", rec.Kind)
	}
	if rec.Status != want || rec.Format != project.RunFormat {
		t.Fatalf("記録 = %+v（期待する状態 %s）", rec, want)
	}
}

// {"責務":{"TestListRunsShowsTableAndDetail":"oll runs の一覧と1件の表示、--max-parallel の検査を確かめる"},
//
//	"処理":["成功のFlowを1回実行し、一覧に状態 succeeded が出ることを見る","識別子を指定すると、その記録のJSONが出ることを見る",
//	  "--max-parallel に負の値を渡すと拒否されることを見る"]}
func TestListRunsShowsTableAndDetail(t *testing.T) {
	okFlow := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],
		"edges":[{"from":"start.text","to":"end.text"}]}`
	dir := makeProject(t, okFlow, nil, nil)
	var out bytes.Buffer
	if err := RunProject(RunOptions{ProjectDir: dir, Entry: "default", Input: map[string]any{}, Timeout: time.Minute, MaxParallel: 2}, &out); err != nil {
		t.Fatal(err)
	}
	var table bytes.Buffer
	if err := ListRuns(dir, "", &table); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(table.String(), "succeeded") || !strings.Contains(table.String(), "識別子") {
		t.Fatalf("一覧: %s", table.String())
	}
	entries, _ := os.ReadDir(filepath.Join(dir, "runs"))
	id := strings.TrimSuffix(entries[0].Name(), ".json")
	var detail bytes.Buffer
	if err := ListRuns(dir, id, &detail); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(detail.String(), `"status": "succeeded"`) {
		t.Fatalf("詳細: %s", detail.String())
	}
	if _, err := ParseRunArgs([]string{"--max-parallel", "-1", dir}, io.Discard); err == nil {
		t.Fatal("負の --max-parallel は拒否するはずです")
	}
}
