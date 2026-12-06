package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestRunBenchRecordsArtifactAndRefusesOtherOnResume":"RunBench を実際に動かし、プリセットの成果物が結果に記録され、成果物の違う途中結果の再開を止めることを確かめる"},
//
//	"処理":["プリセットつきで1回実行し、結果に成果物の id と要約が入ることを見る","成果物の違う途中結果を用意し、--resume 相当で続きを止めることを見る","定義を2つ渡した再開は、単一定義の検査で止まることを見る"],
//	"引数":{"t":"テストの状態"}}
func TestRunBenchRecordsArtifactAndRefusesOtherOnResume(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	srv := fakeChat(t, "答えは2です")
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "bench-artifact", "")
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
	presetDir := t.TempDir()
	preset := writePresetForTest(t, presetDir, `"base-sha-1"`)
	opts := BenchOptions{ProjectDir: p.Dir, SuitePaths: []string{suite}, Capability: "llm.chat", Timeout: time.Minute, PresetPath: preset, Parallel: 2}

	var out bytes.Buffer
	if err := RunBench(opts, &out); err != nil {
		t.Fatalf("RunBench: %v", err)
	}
	if !strings.Contains(out.String(), "平均応答") {
		t.Fatalf("平均応答の行がありません: %s", out.String())
	}
	saved, err := filepath.Glob(filepath.Join(p.Dir, "results", "benchmarks", "smoke-*.json"))
	if err != nil || len(saved) != 1 {
		t.Fatalf("保存結果 = %v (%v)", saved, err)
	}
	r, err := LoadBenchReport(saved[0])
	if err != nil {
		t.Fatal(err)
	}
	if r.Artifact != "base-q8" || r.ArtifactDigest != "base-sha-1" {
		t.Fatalf("成果物の記録が違います: %q %q", r.Artifact, r.ArtifactDigest)
	}

	// 成果物の違う途中結果は、同じ定義と MOD でも再開しない
	prior := bench.Report{Suite: "smoke", Capability: "llm.chat", Total: 2, Mod: "official.llm", ArtifactDigest: "other-sha"}
	partial, err := bench.WritePartial(filepath.Join(p.Dir, "results", "benchmarks", "partial"), prior)
	if err != nil {
		t.Fatal(err)
	}
	resume := opts
	resume.ResumePath = partial
	if err := RunBench(resume, &bytes.Buffer{}); err == nil || !strings.Contains(err.Error(), "成果物") {
		t.Fatalf("成果物の違う途中結果を再開しています: %v", err)
	}

	// 定義を2つ渡して再開すると、単一定義の検査で止まる（CLI を通らない呼出しでも）
	suite2 := filepath.Join(t.TempDir(), "suite2.json")
	if err := os.WriteFile(suite2, []byte(strings.Replace(cliSuite, `"smoke"`, `"smoke2"`, 1)), 0o644); err != nil {
		t.Fatal(err)
	}
	two := opts
	two.SuitePaths = []string{suite, suite2}
	two.ResumePath = partial
	if err := RunBench(two, &bytes.Buffer{}); err == nil || !strings.Contains(err.Error(), "1つ") {
		t.Fatalf("定義を2つ渡した再開を止めていません: %v", err)
	}
}
