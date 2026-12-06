package cli

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// 試験用の定義（1問目は合格、2問目は不合格になる）。
const cliSuite = `{"format":"open-llm-learner.benchmark","format_version":"1","id":"smoke",
"params":{"temperature":0,"max_tokens":64},
"cases":[
 {"id":"contains-2","messages":[{"role":"user","content":"1+1は？"}],"expect":{"type":"contains","value":"2"}},
 {"id":"equals-6","messages":[{"role":"user","content":"2*3は？"}],"expect":{"type":"equals","value":"6"}}
]}`

// {"責務":{"fakeChat":"OpenAI互換の応答を返す試験用サーバーを作る（答えは常に content）"},
//
//	"引数":{"t":"試験の枠","content":"返す答え"},"戻り値":{"srv":"起動したサーバー（試験の終わりに閉じる）"}}
func fakeChat(t *testing.T, content string) *httptest.Server {
	t.Helper()
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{"choices": []map[string]any{{
			"message":       map[string]any{"role": "assistant", "content": content},
			"finish_reason": "stop",
		}}})
	}))
	t.Cleanup(srv.Close)
	return srv
}

// {"責務":{"TestParseBenchArgs":"oll bench の引数の既定値と誤りを確かめる"},
//
//	"処理":["既定の能力名と指定を読む","--suite が無い・Projectの指定が無い場合は誤りにする"]}
func TestParseBenchArgs(t *testing.T) {
	opts, err := ParseBenchArgs([]string{"--suite", "s.json", "./proj"}, &bytes.Buffer{})
	if err != nil {
		t.Fatal(err)
	}
	if opts.Capability != "llm.chat" || len(opts.SuitePaths) != 1 || opts.SuitePaths[0] != "s.json" || opts.ProjectDir != "./proj" {
		t.Fatalf("opts = %+v", opts)
	}
	if _, err := ParseBenchArgs([]string{"./proj"}, &bytes.Buffer{}); err == nil {
		t.Error("--suite が無いのに通りました")
	}
	if _, err := ParseBenchArgs([]string{"--suite", "s.json"}, &bytes.Buffer{}); err == nil {
		t.Error("Projectの指定が無いのに通りました")
	}
}

// {"責務":{"TestRunBenchRejectsUnboundCapability":"能力が束縛されていない時は、解かせる前に止まることを確かめる"},
//
//	"処理":["束縛の無いProjectと定義を用意する","RunBench が束縛の誤りを返すことを見る"]}
func TestRunBenchRejectsUnboundCapability(t *testing.T) {
	dir := makeProject(t, `{"format":"open-llm-learner.flow","format_version":"1","nodes":[{"id":"start","type":"start"},{"id":"end","type":"end"}],"edges":[]}`, nil, nil)
	suite := filepath.Join(t.TempDir(), "suite.json")
	if err := os.WriteFile(suite, []byte(cliSuite), 0o644); err != nil {
		t.Fatal(err)
	}
	err := RunBench(BenchOptions{ProjectDir: dir, SuitePaths: []string{suite}, Capability: "llm.chat", Timeout: time.Minute}, &bytes.Buffer{})
	if err == nil || !strings.Contains(err.Error(), "束縛されていません") {
		t.Fatalf("err = %v", err)
	}
}

// {"責務":{"TestRunBenchScoresThroughLLMMod":"official.llm を llm.chat に束縛し、採点結果を保存まで行うことを確かめる"},
//
//	"処理":["試験用のチャットサーバーを立て、endpoint を既定値として束縛する","host.network を付与したProjectで定義を実行する",
//	  "1/2 合格の概要と、results/benchmarks の保存を見る"]}
func TestRunBenchScoresThroughLLMMod(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	srv := fakeChat(t, "答えは2です")
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "bench-demo", "")
	if err != nil {
		t.Fatal(err)
	}
	modsDir := filepath.Join(p.Dir, "packages", "mods")
	if err := os.MkdirAll(modsDir, 0o755); err != nil {
		t.Fatal(err)
	}
	buildMod(t, modsDir, "official.llm", "llm", "llm-mod")
	p.Capabilities = map[string]project.Binding{"llm.chat": {Mod: "official.llm", Action: "chat",
		Defaults: map[string]any{"endpoint": srv.URL}}}
	p.Mods = []project.ModRef{{ID: "official.llm", Version: "0.1.0", Permissions: []string{"host.network"}}}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	suite := filepath.Join(t.TempDir(), "suite.json")
	if err := os.WriteFile(suite, []byte(cliSuite), 0o644); err != nil {
		t.Fatal(err)
	}

	var out bytes.Buffer
	opts := BenchOptions{ProjectDir: p.Dir, SuitePaths: []string{suite}, Capability: "llm.chat", Timeout: time.Minute}
	if err := RunBench(opts, &out); err != nil {
		t.Fatalf("RunBench: %v", err)
	}
	recs := mustListRuns(t, p.Dir)
	if len(recs) != 1 || recs[0].Kind != project.KindBench || recs[0].Entry != "smoke" {
		t.Fatalf("ベンチマークの実行記録 = %+v", recs)
	}
	if recs[0].Output["passed"] != float64(1) || recs[0].Nodes["equals-6"] != "failed" || recs[0].NodeErrors["equals-6"] == "" {
		t.Fatalf("記録の内容が違います: %+v", recs[0])
	}
	if !strings.Contains(out.String(), "合格 1 / 2") || !strings.Contains(out.String(), "equals-6") {
		t.Fatalf("概要が違います: %s", out.String())
	}
	saved, err := filepath.Glob(filepath.Join(p.Dir, "results", "benchmarks", "smoke-*.json"))
	if err != nil || len(saved) != 1 {
		t.Fatalf("保存結果 = %v (%v)", saved, err)
	}
}

// {"責務":{"TestParseBenchArgsRepeatedSuite":"--suite を繰り返すと、その順に定義が並ぶことを確かめる"},
//
//	"処理":["--suite を2回指定して読む","順番どおりに2つ入ることを見る"]}
func TestParseBenchArgsRepeatedSuite(t *testing.T) {
	opts, err := ParseBenchArgs([]string{"--suite", "a.json", "--suite", "b.json", "./proj"}, &bytes.Buffer{})
	if err != nil {
		t.Fatal(err)
	}
	if len(opts.SuitePaths) != 2 || opts.SuitePaths[0] != "a.json" || opts.SuitePaths[1] != "b.json" {
		t.Fatalf("定義の並び = %v", opts.SuitePaths)
	}
}

// {"責務":{"TestRunBenchStopsBeforeRunningWhenAnySuiteIsBroken":"複数の定義のどれかが壊れていると、1つも解かせずに止まることを確かめる"},
//
//	"処理":["正しい定義と壊れた定義を並べて実行する","誤りになり、Projectが開かれる前に止まることを見る"]}
func TestRunBenchStopsBeforeRunningWhenAnySuiteIsBroken(t *testing.T) {
	good := filepath.Join(t.TempDir(), "good.json")
	if err := os.WriteFile(good, []byte(cliSuite), 0o644); err != nil {
		t.Fatal(err)
	}
	bad := filepath.Join(t.TempDir(), "bad.json")
	if err := os.WriteFile(bad, []byte("{not json"), 0o644); err != nil {
		t.Fatal(err)
	}
	err := RunBench(BenchOptions{ProjectDir: t.TempDir(), SuitePaths: []string{good, bad}, Capability: "llm.chat", Timeout: time.Minute}, &bytes.Buffer{})
	if err == nil || !strings.Contains(err.Error(), "bad.json") {
		t.Fatalf("壊れた定義の場所が示されるはずです: %v", err)
	}
}

// {"責務":{"TestRunBenchRunsSeveralSuites":"複数の定義を1回で実行すると、定義ごとに結果と実行記録ができ、全体の合計も出ることを確かめる"},
//
//	"処理":["official.llm を llm.chat に束縛した Project を作る","id の違う定義を2つ、同じ実行で走らせる","定義ごとに結果ファイルと実行記録が1つずつあり、全体の表示が出ることを見る"]}
func TestRunBenchRunsSeveralSuites(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	srv := fakeChat(t, "答えは2です")
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "bench-multi", "")
	if err != nil {
		t.Fatal(err)
	}
	modsDir := filepath.Join(p.Dir, "packages", "mods")
	if err := os.MkdirAll(modsDir, 0o755); err != nil {
		t.Fatal(err)
	}
	buildMod(t, modsDir, "official.llm", "llm", "llm-mod")
	p.Capabilities = map[string]project.Binding{"llm.chat": {Mod: "official.llm", Action: "chat",
		Defaults: map[string]any{"endpoint": srv.URL}}}
	p.Mods = []project.ModRef{{ID: "official.llm", Version: "0.1.0", Permissions: []string{"host.network"}}}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	dir := t.TempDir()
	first := filepath.Join(dir, "first.json")
	second := filepath.Join(dir, "second.json")
	if err := os.WriteFile(first, []byte(cliSuite), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(second, []byte(strings.Replace(cliSuite, `"id":"smoke"`, `"id":"smoke2"`, 1)), 0o644); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	opts := BenchOptions{ProjectDir: p.Dir, SuitePaths: []string{first, second}, Capability: "llm.chat", Timeout: time.Minute}
	if err := RunBench(opts, &out); err != nil {
		t.Fatalf("RunBench: %v", err)
	}
	recs := mustListRuns(t, p.Dir)
	if len(recs) != 2 {
		t.Fatalf("定義ごとに実行記録が1つずつのはずです: %d件", len(recs))
	}
	for _, id := range []string{"smoke", "smoke2"} {
		saved, err := filepath.Glob(filepath.Join(p.Dir, "results", "benchmarks", id+"-*.json"))
		if err != nil || len(saved) != 1 {
			t.Fatalf("%s の結果ファイルが1つのはずです: %v %v", id, saved, err)
		}
	}
	if !strings.Contains(out.String(), "smoke: 合格 1 / 2") || !strings.Contains(out.String(), "smoke2: 合格 1 / 2") || !strings.Contains(out.String(), "全体: 合格 2 / 4") {
		t.Fatalf("表示が違います:\n%s", out.String())
	}
}

// {"責務":{"TestParseBenchArgsRejectsEmptyAndDuplicateSuite":"空の --suite と同じ定義の重複を実行前に拒否することを確かめる"},
//
//	"引数":{"t":"テストの状態"},
//	"補足":"空の指定と重複は、読込みより前にエラーにする"}
func TestParseBenchArgsRejectsEmptyAndDuplicateSuite(t *testing.T) {
	if _, err := ParseBenchArgs([]string{"--suite", "", "./proj"}, &bytes.Buffer{}); err == nil {
		t.Fatal("空の --suite を拒否していません")
	}
	if _, err := ParseBenchArgs([]string{"--suite", "a.json", "--suite", "a.json", "./proj"}, &bytes.Buffer{}); err == nil {
		t.Fatal("同じ --suite の重複を拒否していません")
	}
}

// {"責務":{"TestParseBenchArgsResumeNeedsOneSuite":"--resume は --suite を2つ指定した時に拒否することを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestParseBenchArgsResumeNeedsOneSuite(t *testing.T) {
	_, err := ParseBenchArgs([]string{"--resume", "p.json", "--suite", "a.json", "--suite", "b.json", "proj"}, &bytes.Buffer{})
	if err == nil {
		t.Fatal("--resume と --suite の2つ指定を拒否していません")
	}
}
