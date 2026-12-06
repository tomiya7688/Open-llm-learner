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

// {"責務":{"wiringProject":"試験用に、答えの MOD と判定の MOD（要約つき）を持つプロジェクトを作る"},
//
//	"戻り値":{"p":"試験用のプロジェクト"}}
func wiringProject() *project.Project {
	return &project.Project{Mods: []project.ModRef{
		{ID: "ans", Version: "1.0.0", Digest: "ans-d1"},
		{ID: "judge", Version: "2.0.0", Digest: "judge-d1"},
	}}
}

// {"責務":{"TestModsForRunWiresJudgeOnlyWhenUsed":"判定を使う時だけ判定の MOD の id と要約が入り、使わない時は空のままであることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModsForRunWiresJudgeOnlyWhenUsed(t *testing.T) {
	p := wiringProject()
	used := modsForRun(p, "ans", "judge", true)
	if used.Mod != "ans" || used.Digest != "ans-d1" || used.JudgeMod != "judge" || used.JudgeDigest != "judge-d1" || !used.UsesJudge {
		t.Fatalf("判定を使う時の値が違います: %+v", used)
	}
	unused := modsForRun(p, "ans", "judge", false)
	if unused.JudgeMod != "" || unused.JudgeDigest != "" || unused.UsesJudge {
		t.Fatalf("判定を使わない時に判定の値が入っています: %+v", unused)
	}
}

// {"責務":{"TestRecordModsWritesResultFields":"結果に答えと判定の MOD の id・版・要約が書かれ、判定を使わない結果には判定の値が無いことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestRecordModsWritesResultFields(t *testing.T) {
	p := wiringProject()
	var with bench.Report
	recordMods(&with, p, "ans", "judge", true)
	if with.Mod != "ans" || with.ModVersion != "1.0.0" || with.ModDigest != "ans-d1" || with.JudgeMod != "judge" || with.JudgeDigest != "judge-d1" {
		t.Fatalf("判定ありの記録が違います: %+v", with)
	}
	var without bench.Report
	recordMods(&without, p, "ans", "judge", false)
	if without.JudgeMod != "" || without.JudgeDigest != "" {
		t.Fatalf("判定なしの結果に判定の値が入っています: %+v", without)
	}
}

// {"責務":{"TestRecordedModsDriveResumeCheck":"結果に記録した MOD の値を、そのまま再開の確認に使い、中身が変わったら止まることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestRecordedModsDriveResumeCheck(t *testing.T) {
	p := wiringProject()
	var partial bench.Report
	recordMods(&partial, p, "ans", "judge", true)
	// 同じ MOD のまま再開すれば通る
	if err := checkResumeMods(partial, modsForRun(p, "ans", "judge", true)); err != nil {
		t.Fatalf("同じ MOD なのに止めています: %v", err)
	}
	// 答えの MOD の要約が変わったら止まる
	p.Mods[0].Digest = "ans-d2"
	if err := checkResumeMods(partial, modsForRun(p, "ans", "judge", true)); err == nil {
		t.Fatal("答えの MOD の要約が変わったのに再開を止めていません")
	}
	// 判定の MOD の要約が変わったら止まる（判定を使う時）
	p.Mods[0].Digest = "ans-d1"
	p.Mods[1].Digest = "judge-d2"
	if err := checkResumeMods(partial, modsForRun(p, "ans", "judge", true)); err == nil {
		t.Fatal("判定の MOD の要約が変わったのに再開を止めていません")
	}
}

// {"責務":{"TestDigestNoticesForMissingDigest":"要約を宣言していない MOD に、中身の変化を確かめられない注意が出て、宣言済みなら出ないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestDigestNoticesForMissingDigest(t *testing.T) {
	p := wiringProject()
	if lines := digestNotices(p, resumeMods{Mod: "ans", Digest: "ans-d1", UsesJudge: true, JudgeMod: "judge", JudgeDigest: "judge-d1"}); len(lines) != 0 {
		t.Fatalf("宣言済みなのに注意が出ています: %v", lines)
	}
	lines := digestNotices(p, resumeMods{Mod: "ans", Digest: "", UsesJudge: true, JudgeMod: "judge", JudgeDigest: ""})
	if len(lines) != 2 || !strings.Contains(lines[0], "MOD ans") || !strings.Contains(lines[0], "要約（digest）が宣言されていない") || !strings.Contains(lines[1], "判定の MOD judge") {
		t.Fatalf("要約の無い MOD の注意が違います: %v", lines)
	}
	// 判定を使わない時は、判定の注意を出さない
	if lines := digestNotices(p, resumeMods{Mod: "ans", Digest: "ans-d1", UsesJudge: false, JudgeMod: "judge"}); len(lines) != 0 {
		t.Fatalf("判定を使わないのに判定の注意が出ています: %v", lines)
	}
}

// {"責務":{"TestDigestNoticeForUnregisteredMod":"project.json に登録の無い MOD は、要約の注意と区別して登録が要ることを知らせる"},
//
//	"引数":{"t":"テストの状態"}}
func TestDigestNoticeForUnregisteredMod(t *testing.T) {
	p := wiringProject()
	lines := digestNotices(p, resumeMods{Mod: "unknown", Digest: ""})
	if len(lines) != 1 || !strings.Contains(lines[0], "登録されていない") || !strings.Contains(lines[0], "登録してください") || strings.Contains(lines[0], "要約（digest）が宣言") {
		t.Fatalf("登録の無い MOD の注意が違います: %v", lines)
	}
	// 判定の MOD が未登録の時も、判定の注意を出す
	lines = digestNotices(p, resumeMods{Mod: "ans", Digest: "ans-d1", UsesJudge: true, JudgeMod: "unknown"})
	if len(lines) != 1 || !strings.Contains(lines[0], "判定の MOD unknown") || !strings.Contains(lines[0], "登録されていない") {
		t.Fatalf("判定の MOD の未登録の注意が違います: %v", lines)
	}
	// 答えと判定が同じ MOD なら、注意は1行だけ
	same := digestNotices(p, resumeMods{Mod: "ans", Digest: "", UsesJudge: true, JudgeMod: "ans", JudgeDigest: ""})
	if len(same) != 1 || !strings.Contains(same[0], "MOD（答えと判定） ans") || !strings.Contains(same[0], "要約（digest）が宣言されていない") {
		t.Fatalf("同じ MOD の注意が重複しているか、表示が違います: %v", same)
	}
}

// {"責務":{"TestAnyHasJudgeCase":"定義のどれかに judge の問題があれば true、無ければ false を返すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestAnyHasJudgeCase(t *testing.T) {
	plain := bench.Suite{ID: "a", Cases: []bench.Case{{ID: "q", Expect: bench.Expect{Type: bench.ExpectContains, Value: "x"}}}}
	judged := bench.Suite{ID: "b", Cases: []bench.Case{{ID: "q", Expect: bench.Expect{Type: bench.ExpectJudge, Value: "x"}}}}
	if anyHasJudgeCase([]bench.Suite{plain}) {
		t.Fatal("judge の無い定義を判定ありとしています")
	}
	if !anyHasJudgeCase([]bench.Suite{plain, judged}) {
		t.Fatal("judge の問題を含む定義を見落としています")
	}
}

// {"責務":{"TestRunBenchRecordsModDigestAndNotice":"実際に RunBench を動かし、要約が無い時は注意を出し、要約を宣言すると注意が消えて結果に要約が入ることを確かめる"},
//
//	"処理":["要約の無い MOD で1回実行し、注意が出て結果の要約が空であることを見る","project.json に要約を宣言して再度実行し、注意が無く結果に要約が入ることを見る"],
//	"引数":{"t":"テストの状態"}}
func TestRunBenchRecordsModDigestAndNotice(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	srv := fakeChat(t, "答えは2です")
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "bench-digest", "")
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
	opts := BenchOptions{ProjectDir: p.Dir, SuitePaths: []string{suite}, Capability: "llm.chat", Timeout: time.Minute}

	// 1回目: 要約を宣言していないので注意が出て、結果の要約は空
	var first bytes.Buffer
	if err := RunBench(opts, &first); err != nil {
		t.Fatalf("RunBench（要約なし）: %v", err)
	}
	if !strings.Contains(first.String(), "要約（digest）が宣言されていない") {
		t.Fatalf("要約が無いのに注意が出ていません: %s", first.String())
	}
	saved1, err := filepath.Glob(filepath.Join(p.Dir, "results", "benchmarks", "smoke-*.json"))
	if err != nil || len(saved1) != 1 {
		t.Fatalf("1回目の保存結果 = %v (%v)", saved1, err)
	}
	r1, err := LoadBenchReport(saved1[0])
	if err != nil {
		t.Fatal(err)
	}
	if r1.Mod != "official.llm" || r1.ModVersion != "0.1.0" || r1.ModDigest != "" {
		t.Fatalf("1回目の記録が違います: mod=%q version=%q digest=%q", r1.Mod, r1.ModVersion, r1.ModDigest)
	}

	// 2回目: 要約を宣言すると、注意は出ず、結果に要約が入る
	// 宣言する要約は、MOD のフォルダの実際の要約と一致している必要がある
	want, err := project.PackageDigest(filepath.Join(modsDir, "official.llm"))
	if err != nil {
		t.Fatal(err)
	}
	p.Mods[0].Digest = want
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	var second bytes.Buffer
	if err := RunBench(opts, &second); err != nil {
		t.Fatalf("RunBench（要約あり）: %v", err)
	}
	if strings.Contains(second.String(), "注意:") {
		t.Fatalf("要約を宣言したのに注意が出ています: %s", second.String())
	}
	all, err := filepath.Glob(filepath.Join(p.Dir, "results", "benchmarks", "smoke-*.json"))
	if err != nil || len(all) != 2 {
		t.Fatalf("2回目の後の保存結果 = %v (%v)", all, err)
	}
	found := false
	for _, f := range all {
		r, err := LoadBenchReport(f)
		if err != nil {
			t.Fatal(err)
		}
		if r.ModDigest == want {
			found = true
		}
	}
	if !found {
		t.Fatalf("要約を宣言した後の結果に、要約 %s が入っていません", want)
	}
}
