// Package permission は、MODに付与された権限を管理する。
// 設計: docs/mod-package-v1.md（Permissions）、docs/mod-protocol-v1.md（PERMISSION_DENIED）
package permission

import (
	"fmt"
	"sync"

	"github.com/tomiya7688/open-llm-learner/core/internal/manifest"
	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
)

// 権限が無いことを表す誤りの符号（仕様の予約符号）。
const CodeDenied = "PERMISSION_DENIED"

// {"責務":{"Policy":"どのMODに、どの権限を付与したかを保持する"},
//
//	"処理":["MODごとに付与した権限の集合を持つ","付与・取消しを直列にする"],
//	"フィールド":{"mu":"grantsを守る鍵","grants":"MOD id → 付与した権限の集合"}}
type Policy struct {
	mu     sync.Mutex
	grants map[string]map[string]bool
}

// {"責務":{"NewPolicy":"権限を何も付与していない方針を作る"},"戻り値":{"p":"空のPolicy"}}
func NewPolicy() *Policy {
	return &Policy{grants: map[string]map[string]bool{}}
}

// {"責務":{"Grant":"利用者が、MODに権限を付与する"},
//
//	"処理":["MODの集合を作る（無ければ）","権限を入れる"],
//	"引数":{"modID":"MODのid","perm":"権限名（例: host.filesystem.read）"}}
func (p *Policy) Grant(modID, perm string) {
	p.mu.Lock()
	defer p.mu.Unlock()
	if p.grants[modID] == nil {
		p.grants[modID] = map[string]bool{}
	}
	p.grants[modID][perm] = true
}

// {"責務":{"Revoke":"利用者が、MODの権限を取り消す"},
//
//	"引数":{"modID":"MODのid","perm":"権限名"},"副作用":"以後その権限は拒否される"}
func (p *Policy) Revoke(modID, perm string) {
	p.mu.Lock()
	defer p.mu.Unlock()
	delete(p.grants[modID], perm)
}

// {"責務":{"Require":"MODが、宣言済みかつ付与済みの権限を全て持つかを確かめる"},
//
//	"処理":["manifestで宣言された各権限について、付与されているかを見る（無ければ拒否）"],
//	"引数":{"m":"MODのmanifest"},
//	"戻り値":{"err":"全て満たせばnil"},
//	"エラー":{"*mod.Error":"符号は PERMISSION_DENIED。付与されていない権限がある"}}
func (p *Policy) Require(m manifest.Manifest) error {
	p.mu.Lock()
	defer p.mu.Unlock()
	// 宣言済みの権限は m.Permissions に入っている。ここでは付与の有無だけを見る
	for _, perm := range m.Permissions {
		if !p.grants[m.ID][perm] {
			return &mod.Error{Code: CodeDenied,
				Message: fmt.Sprintf("MOD %s は権限 %s が付与されていません", m.ID, perm)}
		}
	}
	return nil
}
