// Package host は、Coreが登録したMODを解決し、権限を確かめてから呼び出し、MOD間のcallを中継する。
// 設計: docs/mod-protocol-v1.md（MOD-to-Core calls）、docs/mod-package-v1.md（依存・権限）
package host

import (
	"context"
	"encoding/json"
	"fmt"
	"path/filepath"
	"sort"
	"strings"
	"sync"

	"github.com/tomiya7688/open-llm-learner/core/internal/manifest"
	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 仕様の予約符号（mod-protocol-v1.md）。
const (
	codeInvalidRequest    = "INVALID_REQUEST"
	codeCapabilityMissing = "CAPABILITY_NOT_FOUND"
	codeActionMissing     = "ACTION_NOT_FOUND"
	codeDenied            = permission.CodeDenied
)

// {"責務":{"Host":"登録されたMODの解決・権限の確認・呼出・MOD間の中継を行う"},
//
//	"処理":["登録されたmanifestと、起動中のプロセスを持つ","能力名から提供者を、MOD名から直接の対象を決める"],
//	"フィールド":{"mu":"下の表を守る鍵","policy":"権限の方針","mods":"id → 登録情報",
//	  "bindings":"能力名 → 提供するMODのid（プロジェクトの選択）","procs":"id → 起動中のプロセス"}}
type Host struct {
	mu       sync.Mutex
	policy   *permission.Policy
	mods     map[string]registered
	bindings map[string]string
	defaults map[string]map[string]any
	procs    map[string]*mod.Process
}

// {"責務":{"registered":"登録されたMODの情報を保持する"},
//
//	"フィールド":{"m":"manifest","dir":"パッケージのフォルダ"}}
type registered struct {
	m   manifest.Manifest
	dir string
}

// {"責務":{"New":"権限の方針を受け取り、空の Host を作る"},
//
//	"引数":{"policy":"権限の方針"},"戻り値":{"h":"Host"}}
func New(policy *permission.Policy) *Host {
	return &Host{
		policy:   policy,
		mods:     map[string]registered{},
		bindings: map[string]string{},
		defaults: map[string]map[string]any{},
		procs:    map[string]*mod.Process{},
	}
}

// {"責務":{"Register":"MODパッケージを読み、登録する"},
//
//	"処理":["mod.jsonを読んで検査する","同じidが無いかを見る","登録する"],
//	"引数":{"dir":"MODパッケージのフォルダ"},"戻り値":{"m":"登録したmanifest"},
//	"エラー":{"error":"mod.jsonの不正、またはidの重複"}}
func (h *Host) Register(dir string) (manifest.Manifest, error) {
	m, err := manifest.Load(dir)
	if err != nil {
		return manifest.Manifest{}, err
	}
	h.mu.Lock()
	defer h.mu.Unlock()
	if _, dup := h.mods[m.ID]; dup {
		return manifest.Manifest{}, fmt.Errorf("MOD id %q は既に登録されています", m.ID)
	}
	h.mods[m.ID] = registered{m: m, dir: dir}
	return m, nil
}

// {"責務":{"Bind":"能力名の提供者を、プロジェクトの選択として決める"},
//
//	"処理":["提供者が登録されているかを見る","その能力を提供しているかを見る","選択を記録する"],
//	"引数":{"capability":"能力名","modID":"提供するMODのid"},
//	"エラー":{"error":"未登録、または能力を提供していない"}}
func (h *Host) Bind(capability, modID string) error {
	h.mu.Lock()
	defer h.mu.Unlock()
	r, ok := h.mods[modID]
	if !ok {
		return fmt.Errorf("MOD %q は登録されていません", modID)
	}
	if actionFor(r.m, capability) == "" {
		return fmt.Errorf("MOD %q は能力 %q を提供していません", modID, capability)
	}
	h.bindings[capability] = modID
	return nil
}

// {"責務":{"actionFor":"manifestの中から、その能力を提供する動作名を1つ選ぶ（名前順で最初）"},
//
//	"引数":{"m":"manifest","capability":"能力名"},"戻り値":{"action":"動作名（無ければ空）"}}
func actionFor(m manifest.Manifest, capability string) string {
	names := make([]string, 0, len(m.Provides))
	for name := range m.Provides {
		names = append(names, name)
	}
	sort.Strings(names)
	for _, name := range names {
		if m.Provides[name].Capability == capability {
			return name
		}
	}
	return ""
}

// {"責務":{"resolve":"呼出先を、提供するMODと動作名に決める"},
//
//	"処理":["mod+actionならそのまま確かめる","capabilityなら束縛された提供者から動作名を決める","どちらでもなければ誤り"],
//	"引数":{"t":"呼出先の指定"},"戻り値":{"id":"提供するMODのid","action":"動作名"},
//	"エラー":{"*mod.Error":"対象が無い・不正"}}
func (h *Host) resolve(t protocol.Target) (string, string, error) {
	h.mu.Lock()
	defer h.mu.Unlock()
	switch {
	case t.Mod != "":
		r, ok := h.mods[t.Mod]
		if !ok {
			return "", "", &mod.Error{Code: codeCapabilityMissing, Message: fmt.Sprintf("MOD %q は登録されていません", t.Mod)}
		}
		if _, ok := r.m.Provides[t.Action]; !ok {
			return "", "", &mod.Error{Code: codeActionMissing, Message: fmt.Sprintf("MOD %q に動作 %q はありません", t.Mod, t.Action)}
		}
		return t.Mod, t.Action, nil
	case t.Capability != "":
		id, ok := h.bindings[t.Capability]
		if !ok {
			return "", "", &mod.Error{Code: codeCapabilityMissing, Message: fmt.Sprintf("能力 %q に提供者が束縛されていません", t.Capability)}
		}
		return id, actionFor(h.mods[id].m, t.Capability), nil
	default:
		return "", "", &mod.Error{Code: codeInvalidRequest, Message: "呼出先（capability か mod）がありません"}
	}
}

// {"責務":{"Invoke":"呼出先を解決し、呼出側に依存が宣言されているかと権限を確かめてから、MODの動作を呼ぶ"},
//
//	"処理":["呼出先を解決する","呼出元（MOD）なら、依存に宣言されているかを見る（自己呼出は拒否）",
//	  "提供者の権限が付与されているかを見る","プロセスを用意して動作を呼ぶ"],
//	"引数":{"ctx":"期限と取消し","caller":"呼出元のMODのid（Flowなど外からの呼出は空）","t":"呼出先","input":"入力"},
//	"戻り値":{"output":"結果（不透明なJSON）"},
//	"エラー":{"*mod.Error":"PERMISSION_DENIED、CAPABILITY_NOT_FOUND、ACTION_NOT_FOUND、INVALID_REQUEST、またはMODの誤り"}}
func (h *Host) Invoke(ctx context.Context, caller string, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	providerID, action, err := h.resolve(t)
	if err != nil {
		return nil, err
	}
	if t.Capability != "" {
		if input, err = h.applyDefaults(t.Capability, input); err != nil {
			return nil, err
		}
	}
	if caller != "" {
		if err := h.checkCall(caller, providerID); err != nil {
			return nil, err
		}
	}
	h.mu.Lock()
	r := h.mods[providerID]
	h.mu.Unlock()
	if err := h.policy.Require(r.m); err != nil {
		return nil, err
	}
	p, err := h.process(ctx, r)
	if err != nil {
		return nil, err
	}
	return p.Invoke(ctx, action, input)
}

// {"責務":{"BindDefaults":"能力に既定の入力を結びつける（Projectの設定）"},
//
//	"処理":["既定値を記録する（同じ能力は上書き）"],
//	"引数":{"capability":"能力名","defaults":"既定の入力（オブジェクト）"}}
func (h *Host) BindDefaults(capability string, defaults map[string]any) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.defaults[capability] = defaults
}

// {"責務":{"applyDefaults":"能力の既定値を呼出の入力へ足す（呼出の入力の値が優先する）"},
//
//	"処理":["既定値が無ければ入力をそのまま返す","入力を既定値の上に重ねる（入力が空なら既定値だけ、null は既定値を消さない）","JSONにして返す"],
//	"引数":{"capability":"能力名","input":"呼出の入力（JSON）"},"戻り値":{"merged":"合わせた入力（JSON）"},
//	"エラー":{"*mod.Error":"入力がJSONのオブジェクトでない（INVALID_REQUEST）"}}
func (h *Host) applyDefaults(capability string, input json.RawMessage) (json.RawMessage, error) {
	h.mu.Lock()
	defaults := h.defaults[capability]
	h.mu.Unlock()
	if len(defaults) == 0 {
		return input, nil
	}
	merged := make(map[string]any, len(defaults))
	for k, v := range defaults {
		merged[k] = v
	}
	if len(input) > 0 && string(input) != "null" {
		var in map[string]any
		if err := json.Unmarshal(input, &in); err != nil {
			return nil, &mod.Error{Code: codeInvalidRequest, Message: "入力はJSONのオブジェクトにしてください"}
		}
		for k, v := range in {
			// null は「指定なし」として扱い、既定値を消さない（Flowで未接続の入力が null で届くため）
			if v != nil {
				merged[k] = v
			}
		}
	}
	return json.Marshal(merged)
}

// {"責務":{"checkCall":"呼出元が、呼出先を依存として宣言しているかを確かめる"},
//
//	"処理":["自己呼出を拒否する","呼出元の依存に呼出先が無ければ拒否する"],
//	"引数":{"caller":"呼出元のid","provider":"呼出先のid"},
//	"エラー":{"*mod.Error":"自己呼出は INVALID_REQUEST、依存に無いと PERMISSION_DENIED"}}
func (h *Host) checkCall(caller, provider string) error {
	if caller == provider {
		return &mod.Error{Code: codeInvalidRequest, Message: "自分自身への呼出は未対応です"}
	}
	h.mu.Lock()
	r, ok := h.mods[caller]
	h.mu.Unlock()
	if !ok {
		return &mod.Error{Code: codeDenied, Message: fmt.Sprintf("呼出元 %q は登録されていません", caller)}
	}
	for _, d := range r.m.Dependencies {
		if d.ID == provider {
			return nil
		}
	}
	return &mod.Error{Code: codeDenied, Message: fmt.Sprintf("MOD %s は %s に依存を宣言していません", caller, provider)}
}

// {"責務":{"process":"MODのプロセスを、無ければ起動して返す（起動後はcallを中継する）"},
//
//	"処理":["起動中なら返す","無ければ entry.command を解決して起動する","callの中継先として自分を登録する"],
//	"引数":{"ctx":"起動の期限","r":"登録情報"},"戻り値":{"p":"起動中のプロセス"},
//	"エラー":{"error":"起動の失敗、または未対応の entry.command（mod:// は未実装）"}}
func (h *Host) process(ctx context.Context, r registered) (*mod.Process, error) {
	h.mu.Lock()
	defer h.mu.Unlock()
	if p, ok := h.procs[r.m.ID]; ok {
		return p, nil
	}
	cmd := r.m.Entry.Command
	if strings.HasPrefix(cmd, "mod://") {
		return nil, fmt.Errorf("MOD %s: mod:// の起動は未実装です", r.m.ID)
	}
	path := filepath.Join(r.dir, cmd)
	p, err := mod.Start(ctx, path, r.m.Entry.Args, nil, r.m.ID, nil)
	if err != nil {
		return nil, err
	}
	id := r.m.ID
	p.SetCallHandler(func(ctx context.Context, msg protocol.Message) (json.RawMessage, error) {
		if msg.Target == nil {
			return nil, &mod.Error{Code: codeInvalidRequest, Message: "call に target がありません"}
		}
		return h.Invoke(ctx, id, *msg.Target, msg.Input)
	})
	h.procs[r.m.ID] = p
	return p, nil
}

// {"責務":{"Shutdown":"起動中の全MODに終了を求める"},
//
//	"処理":["起動中のプロセスを取り出して空にする","それぞれ Shutdown を呼ぶ"]}
func (h *Host) Shutdown() {
	h.mu.Lock()
	procs := h.procs
	h.procs = map[string]*mod.Process{}
	h.mu.Unlock()
	for _, p := range procs {
		_ = p.Shutdown()
	}
}
