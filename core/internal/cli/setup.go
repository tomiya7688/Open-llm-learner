package cli

import (
	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// {"責務":{"openHost":"Projectを開き、MODを探して登録し、能力の束縛と権限の付与を済ませた host を返す"},
//
//	"処理":["Projectを開く","MODを探す（project → 利用者 → 公式の順）","policy と host を作り、MODを登録する",
//	  "能力を束縛し、project.json の権限を付与する"],
//	"引数":{"projectDir":"Projectのフォルダ","userMods":"利用者のMOD置き場（空可）","officialMods":"公式MODの場所（空可）"},
//	"戻り値":{"p":"開いたProject","h":"準備済みの host（使い終わったら Shutdown する）"},
//	"副作用":"MODのプロセスを起動する（Shutdown まで残る）",
//	"エラー":{"error":"Projectを開けない・MODが見つからない・束縛や権限が誤り"}}
func openHost(projectDir, userMods, officialMods string) (*project.Project, *host.Host, error) {
	p, err := project.Open(projectDir)
	if err != nil {
		return nil, nil, err
	}
	found, err := project.Discover(p.ModRoots(userMods, officialMods)...)
	if err != nil {
		return nil, nil, err
	}
	policy := permission.NewPolicy()
	h := host.New(policy)
	if err := project.RegisterAll(h, found); err != nil {
		h.Shutdown()
		return nil, nil, err
	}
	if err := p.Bind(h); err != nil {
		h.Shutdown()
		return nil, nil, err
	}
	if err := p.ApplyGrants(policy, found); err != nil {
		h.Shutdown()
		return nil, nil, err
	}
	return p, h, nil
}
