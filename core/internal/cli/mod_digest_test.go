package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestModDigestPrintsSumThatMatchesProject":"oll mod-digest の出力が、照合に使う要約と同じ値になることを確かめる"},
//
//	"処理":["MODのフォルダを作り、表示された値を取る","同じ値を project の要約として照合すると通ることを見る"]}
func TestModDigestPrintsSumThatMatchesProject(t *testing.T) {
	dir := t.TempDir()
	if err := os.WriteFile(filepath.Join(dir, "mod.json"), []byte("{}"), 0o644); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	if err := ModDigest(dir, &out); err != nil {
		t.Fatal(err)
	}
	d := strings.TrimSpace(out.String())
	if !strings.HasPrefix(d, "sha256:") {
		t.Fatalf("sha256: で始まるはずです: %q", d)
	}
	if err := project.CheckDigest("m.one", d, dir); err != nil {
		t.Fatalf("表示された値で照合が通るはずです: %v", err)
	}
}
