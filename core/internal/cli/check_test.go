package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"TestCheckProject":"oll check が正しい入口を OK と出し、壊れた入口で誤りにすることを確かめる"},
//
//	"処理":["正しい入口を1つ持つProjectを検査し、OK が出ることを見る","入口を壊し、入口の名前を含む誤りになることを見る"]}
func TestCheckProject(t *testing.T) {
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "check", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(p.Dir, "flows"), 0o755); err != nil {
		t.Fatal(err)
	}
	good := `{"format":"open-llm-learner.flow","format_version":"1","nodes":[{"id":"s","type":"start"},{"id":"e","type":"end"}],"edges":[{"from":"s.x","to":"e.x"}]}`
	path := filepath.Join(p.Dir, "flows", "main.flow.json")
	if err := os.WriteFile(path, []byte(good), 0o644); err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"default": "flows/main.flow.json"}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}

	var out bytes.Buffer
	if err := CheckProject(p.Dir, &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), "入口 default: OK") {
		t.Fatalf("出力 = %q", out.String())
	}

	if err := os.WriteFile(path, []byte(`{"format":"open-llm-learner.flow","format_version":"1","nodes":[{"id":"s","type":"start"},{"id":"l","type":"not","inputs":{"b":true}},{"id":"e","type":"end"}],"edges":[]}`), 0o644); err != nil {
		t.Fatal(err)
	}
	err = CheckProject(p.Dir, &bytes.Buffer{})
	if err == nil || !strings.Contains(err.Error(), `入口 "default"`) {
		t.Fatalf("壊れた入口が通りました: %v", err)
	}
}
