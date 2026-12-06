package project

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
)

// {"責務":{"safeFlowPath":"Flowの外部参照の相対パスが、Projectの中に収まるかを確かめて整える"},
//
//	"処理":["絶対パスを拒否する","整えた後に親フォルダへ出るものを拒否する"],
//	"引数":{"rel":"Projectのフォルダからの相対パス"},"戻り値":{"clean":"整えたパス"},
//	"エラー":{"error":"絶対パス、またはProjectの外を指す場合"}}
func safeFlowPath(rel string) (string, error) {
	if filepath.IsAbs(rel) {
		return "", fmt.Errorf("flow の参照は Project の中の相対パスにしてください（%q）", rel)
	}
	clean := filepath.Clean(rel)
	if clean == ".." || strings.HasPrefix(clean, ".."+string(filepath.Separator)) {
		return "", fmt.Errorf("flow の参照が Project の外を指しています（%q）", rel)
	}
	return clean, nil
}

// {"責務":{"resolveFlowRefs":"Flowの call ノードの外部参照（flow）を、Projectの中のファイルを読んで body に入れる（入れ子も含む）"},
//
//	"処理":["call の flow を、安全な相対パスとして読む","循環（同じファイルへの参照）を検出する","読んだFlowを検査し、その中の参照も解決して body に入れる",
//	  "インラインの body の中の参照も解決する"],
//	"引数":{"f":"解決するFlow（書き換える）","stack":"参照をたどる途中のファイル（循環の検出用）"},
//	"エラー":{"error":"読めない・Projectの外・循環・検査の誤り"}}
func (p *Project) resolveFlowRefs(f *flow.Flow, stack []string) error {
	for i := range f.Nodes {
		n := &f.Nodes[i]
		switch {
		case n.Type == flow.TypeCall && n.FlowRef != "":
			clean, err := safeFlowPath(n.FlowRef)
			if err != nil {
				return fmt.Errorf("ノード %q: %w", n.ID, err)
			}
			for _, s := range stack {
				if s == clean {
					return fmt.Errorf("ノード %q: flow の参照が循環しています（%s）", n.ID, clean)
				}
			}
			data, err := os.ReadFile(filepath.Join(p.Dir, clean))
			if err != nil {
				return fmt.Errorf("ノード %q: flow を読めません: %w", n.ID, err)
			}
			sub, err := flow.Parse(data)
			if err != nil {
				return fmt.Errorf("ノード %q の flow（%s）: %w", n.ID, clean, err)
			}
			if err := p.resolveFlowRefs(&sub, append(stack, clean)); err != nil {
				return err
			}
			n.Body = &sub
		case n.Body != nil:
			if err := p.resolveFlowRefs(n.Body, stack); err != nil {
				return err
			}
		}
	}
	return nil
}
