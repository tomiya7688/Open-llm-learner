package cli

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"writePresetForTest":"試験用に、モデルのプリセットを指定の sha256 の形で書く"},
//
//	"引数":{"t":"テストの状態","dir":"書く先","sha":"base_model.sha256 の JSON 値"},"戻り値":{"path":"書いたファイルの場所"}}
func writePresetForTest(t *testing.T, dir, sha string) string {
	t.Helper()
	p := filepath.Join(dir, "m.model-preset.json")
	body := `{"format":"open-llm-learner.model-preset","format_version":1,"id":"base-q8","recipe":"runtime-reference","base_model":{"sha256":` + sha + `}}`
	if err := os.WriteFile(p, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	return p
}

// {"責務":{"TestLoadArtifactReadsSingleAndMultipleDigests":"プリセットの sha256 が文字列の時と配列の時の、成果物の要約を確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestLoadArtifactReadsSingleAndMultipleDigests(t *testing.T) {
	dir := t.TempDir()
	id, d, err := loadArtifact(writePresetForTest(t, dir, `"aa"`))
	if err != nil || id != "base-q8" || d != "aa" {
		t.Fatalf("文字列の sha256: id=%q digest=%q err=%v", id, d, err)
	}
	id, d, err = loadArtifact(writePresetForTest(t, dir, `["aa","bb"]`))
	if err != nil || id != "base-q8" || d != "aa+bb" {
		t.Fatalf("配列の sha256: id=%q digest=%q err=%v", id, d, err)
	}
}

// {"責務":{"TestLoadArtifactRejectsMissingParts":"id や sha256 が無いプリセットを拒否し、誤りに絶対パスを出さないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestLoadArtifactRejectsMissingParts(t *testing.T) {
	dir := t.TempDir()
	if _, _, err := loadArtifact(writePresetForTest(t, dir, `""`)); err == nil {
		t.Fatal("空の sha256 を受け付けています")
	}
	noID := filepath.Join(dir, "noid.json")
	if err := os.WriteFile(noID, []byte(`{"base_model":{"sha256":"aa"}}`), 0o644); err != nil {
		t.Fatal(err)
	}
	_, _, err := loadArtifact(noID)
	if err == nil {
		t.Fatal("id の無いプリセットを受け付けています")
	}
	if strings.Contains(err.Error(), dir) {
		t.Fatalf("誤りに絶対パスが出ています: %v", err)
	}
	if _, _, err := loadArtifact(filepath.Join(dir, "missing.json")); err == nil || strings.Contains(err.Error(), dir) {
		t.Fatalf("存在しないファイルの誤りが違います: %v", err)
	}
}

// {"責務":{"TestResumeRefusesOtherArtifact":"成果物（要約）が違う途中結果は、同じMODでも再開を止め、同じ成果物なら通すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestResumeRefusesOtherArtifact(t *testing.T) {
	prior := bench.Report{Mod: "m", ModDigest: "d", ArtifactDigest: "aa"}
	same := resumeMods{Mod: "m", Digest: "d", ArtifactDigest: "aa"}
	if err := checkResumeMods(prior, same); err != nil {
		t.Fatalf("同じ成果物なのに止めています: %v", err)
	}
	other := resumeMods{Mod: "m", Digest: "d", ArtifactDigest: "bb"}
	if err := checkResumeMods(prior, other); err == nil {
		t.Fatal("成果物の違う途中結果を再開しようとしています")
	}
	// 成果物を使わなかった途中結果を、今だけ成果物つきで続けるのも止める
	noArt := bench.Report{Mod: "m", ModDigest: "d"}
	if err := checkResumeMods(noArt, same); err == nil {
		t.Fatal("成果物の無い途中結果を、成果物つきで続けています")
	}
	// 両方とも成果物が無い時は、従来どおり通す
	if err := checkResumeMods(noArt, resumeMods{Mod: "m", Digest: "d"}); err != nil {
		t.Fatalf("成果物の無い同士なのに止めています: %v", err)
	}
}

// {"責務":{"TestArtifactWarningInComparison":"成果物が違う2つの結果を比べると注意が出て、片方に成果物が無ければ出ないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestArtifactWarningInComparison(t *testing.T) {
	a := bench.Report{Artifact: "base-q8", ArtifactDigest: "aa"}
	b := bench.Report{Artifact: "base-q8", ArtifactDigest: "bb"}
	if lines := ModWarnings(a, b); len(lines) != 1 || !strings.Contains(lines[0], "成果物") {
		t.Fatalf("成果物の違いの注意が出ていません: %v", lines)
	}
	if lines := ModWarnings(a, bench.Report{}); len(lines) != 0 {
		t.Fatalf("片方に成果物が無いのに注意が出ています: %v", lines)
	}
}

// {"責務":{"TestParseBenchArgsParallelBounds":"--parallel は 1 から 16 の間だけを受け付け、既定は 1 になることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestParseBenchArgsParallelBounds(t *testing.T) {
	base := []string{"--suite", "s.json"}
	opts, err := ParseBenchArgs(append(base, "./proj"), &strings.Builder{})
	if err != nil || opts.Parallel != 1 {
		t.Fatalf("既定の並列数: %d (%v)", opts.Parallel, err)
	}
	if _, err := ParseBenchArgs(append(base, "--parallel", "0", "./proj"), &strings.Builder{}); err == nil {
		t.Fatal("0 を受け付けています")
	}
	if _, err := ParseBenchArgs(append(base, "--parallel", "17", "./proj"), &strings.Builder{}); err == nil {
		t.Fatal("17 を受け付けています")
	}
	opts, err = ParseBenchArgs(append(base, "--parallel", "4", "--preset", "p.json", "./proj"), &strings.Builder{})
	if err != nil || opts.Parallel != 4 || opts.PresetPath != "p.json" {
		t.Fatalf("指定の読取り: parallel=%d preset=%q (%v)", opts.Parallel, opts.PresetPath, err)
	}
}

// {"責務":{"TestLoadArtifactRejectsEmptyDigestList":"sha256 が空の要素だけの配列のプリセットを拒否し、空の要約を作らないことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestLoadArtifactRejectsEmptyDigestList(t *testing.T) {
	if _, _, err := loadArtifact(writePresetForTest(t, t.TempDir(), `["",""]`)); err == nil {
		t.Fatal("空の要素だけの sha256 を受け付けています")
	}
}
