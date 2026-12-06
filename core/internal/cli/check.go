package cli

import (
	"fmt"
	"io"
	"sort"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"CheckProject":"Projectの全ての入口とタスクを読み（外部参照の解決を含む）、検査の結果を出力する"},
//
//	"処理":["Projectを開く","入口を名前順に読む","読めた入口は OK と出力し、読めない入口で止めて誤りを返す","タスクの定義を読み、同じく OK または誤りを返す"],
//	"引数":{"projectDir":"Projectのフォルダ","stdout":"結果の出力先"},
//	"エラー":{"error":"Projectを開けない・入口またはタスクの検査の誤り（名前を含む）"}}
func CheckProject(projectDir string, stdout io.Writer) error {
	p, err := project.Open(projectDir)
	if err != nil {
		return err
	}
	names := make([]string, 0, len(p.Entrypoints))
	for n := range p.Entrypoints {
		names = append(names, n)
	}
	sort.Strings(names)
	for _, n := range names {
		if _, err := p.LoadFlow(n); err != nil {
			return fmt.Errorf("入口 %q: %w", n, err)
		}
		fmt.Fprintf(stdout, "入口 %s: OK\n", n)
	}
	// タスクの定義（段階の並び・use・retry・入口）も検査する。
	tasks, err := p.ListTasks()
	if err != nil {
		return err
	}
	for _, id := range tasks {
		if _, err := p.LoadTask(id); err != nil {
			return fmt.Errorf("タスク %q: %w", id, err)
		}
		fmt.Fprintf(stdout, "タスク %s: OK\n", id)
	}
	return nil
}
