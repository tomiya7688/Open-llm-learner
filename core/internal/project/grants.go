package project

import (
	"fmt"

	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
)

// {"責務":{"ApplyGrants":"project.json の mods の権限を、権限の方針へ付与する"},
//
//	"処理":["見つかったMODの宣言した権限を一覧にする","全ての付与が宣言に含まれるかを先に確かめる（1つでも誤りなら何も付与しない）","問題なければ付与する"],
//	"引数":{"policy":"権限の方針","found":"見つかったMODの一覧（宣言の確認に使う）"},
//	"エラー":{"error":"MODが見つからない、またはMODの宣言していない権限を付与しようとした"},
//	"補足":"宣言に無い権限は付与しない（仕様: マニフェストが要求し、プロジェクトが付与を決める）"}
func (p *Project) ApplyGrants(policy *permission.Policy, found []Found) error {
	declared := map[string]map[string]bool{}
	dirs := map[string]string{}
	for _, f := range found {
		set := map[string]bool{}
		for _, perm := range f.Manifest.Permissions {
			set[perm] = true
		}
		declared[f.Manifest.ID] = set
		dirs[f.Manifest.ID] = f.Dir
	}
	for _, ref := range p.Mods {
		set, ok := declared[ref.ID]
		if !ok {
			return fmt.Errorf("権限を付与する MOD %q が見つかりません", ref.ID)
		}
		// 宣言された要約と実際のパッケージが違えば、起動させない（差し替えの検出）。
		if err := CheckDigest(ref.ID, ref.Digest, dirs[ref.ID]); err != nil {
			return err
		}
		for _, perm := range ref.Permissions {
			if !set[perm] {
				return fmt.Errorf("MOD %q は権限 %q を宣言していないため付与できません", ref.ID, perm)
			}
		}
	}
	for _, ref := range p.Mods {
		for _, perm := range ref.Permissions {
			policy.Grant(ref.ID, perm)
		}
	}
	return nil
}
