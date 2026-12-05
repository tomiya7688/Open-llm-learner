package project

import (
	"context"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
)

// 入口のFlowと、外部参照で呼ばれる子Flowを書いたProjectを作る。mainFlow・subFlow は内容。
func writeFlowProject(t *testing.T, mainFlow, subFlow string) *Project {
	t.Helper()
	p, err := Create(filepath.Join(t.TempDir(), "proj"), "flows", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(p.Dir, "flows"), 0o755); err != nil {
		t.Fatal(err)
	}
	must := func(err error) {
		if err != nil {
			t.Fatal(err)
		}
	}
	must(os.WriteFile(filepath.Join(p.Dir, "flows", "main.flow.json"), []byte(mainFlow), 0o644))
	must(os.WriteFile(filepath.Join(p.Dir, "flows", "sub.flow.json"), []byte(subFlow), 0o644))
	p.Entrypoints = map[string]string{"default": "flows/main.flow.json"}
	must(p.Save())
	return p
}

// 子Flow: 入力の text をそのまま返す（mod を使わない）。
const passthroughFlow = `{"format":"open-llm-learner.flow","format_version":"1",
	"nodes":[{"id":"s","type":"start"},{"id":"e","type":"end"}],
	"edges":[{"from":"s.text","to":"e.text"}]}`

// {"責務":{"TestLoadFlowResolvesExternalFlow":"call の flow（外部ファイル）が読まれ、実行されることを確かめる"},
//
//	"処理":["子Flowを参照する入口を作る","読み込んで実行し、入力の text が返ることを見る"]}
func TestLoadFlowResolvesExternalFlow(t *testing.T) {
	mainFlow := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"s","type":"start"},{"id":"c","type":"call","flow":"flows/sub.flow.json"},{"id":"e","type":"end"}],
		"edges":[{"from":"s.text","to":"c.text"},{"from":"c.text","to":"e.text"}]}`
	p := writeFlowProject(t, mainFlow, passthroughFlow)
	f, err := p.LoadFlow("default")
	if err != nil {
		t.Fatalf("LoadFlow: %v", err)
	}
	res, err := f.Run(context.Background(), nil, map[string]any{"text": "abc"})
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["text"] != "abc" {
		t.Fatalf("output = %v", res.Output)
	}
}

// {"責務":{"TestFlowRefRejectsCycleAndEscape":"循環と Project の外への参照を拒否することを確かめる"},
//
//	"処理":["自分自身を参照する子Flowを読ませる","親フォルダを指す参照を読ませる","どちらも誤りになることを見る"]}
func TestFlowRefRejectsCycleAndEscape(t *testing.T) {
	selfRef := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"s","type":"start"},{"id":"c","type":"call","flow":"flows/sub.flow.json"},{"id":"e","type":"end"}],
		"edges":[{"from":"s.text","to":"c.text"},{"from":"c.text","to":"e.text"}]}`
	p := writeFlowProject(t, selfRef, selfRef)
	if _, err := p.LoadFlow("default"); err == nil || !strings.Contains(err.Error(), "循環") {
		t.Fatalf("循環が検出されません: %v", err)
	}

	escape := strings.Replace(selfRef, "flows/sub.flow.json", "../outside.flow.json", 1)
	p2 := writeFlowProject(t, escape, passthroughFlow)
	if _, err := p2.LoadFlow("default"); err == nil || !strings.Contains(err.Error(), "Project の外") {
		t.Fatalf("Project の外の参照が通りました: %v", err)
	}
}

// {"責務":{"TestCallNeedsBodyOrFlow":"call に body と flow の両方、または両方とも無い時は検査で拒否することを確かめる"},
//
//	"処理":["両方無しと両方有りを読ませる","誤りになることを見る"]}
func TestCallNeedsBodyOrFlow(t *testing.T) {
	none := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"s","type":"start"},{"id":"c","type":"call"},{"id":"e","type":"end"}],"edges":[]}`
	if _, err := flow.Parse([]byte(none)); err == nil {
		t.Fatal("body も flow も無い call が通りました")
	}
	both := `{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"s","type":"start"},{"id":"c","type":"call","flow":"x.json","body":{"format":"open-llm-learner.flow","format_version":"1","nodes":[{"id":"s","type":"start"},{"id":"e","type":"end"}],"edges":[]}},{"id":"e","type":"end"}],
		"edges":[]}`
	if _, err := flow.Parse([]byte(both)); err == nil {
		t.Fatal("body と flow の両方がある call が通りました")
	}
}
