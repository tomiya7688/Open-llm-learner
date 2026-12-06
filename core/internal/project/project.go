// Package project は、Projectのフォルダと project.json を作り、開き、保存する。
// 設計: docs/project-format-v1.md
package project

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/host"
)

// 対応する project.json の形式名と版（版は整数の 1）。
const (
	FormatName    = "open-llm-learner.project"
	FormatVersion = 1
)

// ファイル名。
const fileName = "project.json"

// ErrInvalid は、project.json が仕様に合わないことを表す。
var ErrInvalid = errors.New("project: 不正な project.json")

// {"責務":{"Project":"project.json の内容を表す"},
//
//	"フィールド":{"Dir":"Projectのフォルダ（保存しない）","Format":"形式名","FormatVersion":"形式の版",
//	  "ID":"Projectのid","Name":"表示名","Entrypoints":"入口の名前 → Flowのファイル",
//	  "Mods":"選んだMODの一覧","Capabilities":"能力名 → 提供するMODと動作",
//	  "Configs":"設定ファイル","Refs":"参照ファイル","Schemas":"スキーマ","Metadata":"任意の情報"}}
type Project struct {
	Dir           string             `json:"-"`
	Format        string             `json:"format"`
	FormatVersion int                `json:"format_version"`
	ID            string             `json:"id"`
	Name          string             `json:"name,omitempty"`
	Entrypoints   map[string]string  `json:"entrypoints,omitempty"`
	Mods          []ModRef           `json:"mods,omitempty"`
	Capabilities  map[string]Binding `json:"capabilities,omitempty"`
	Configs       map[string]string  `json:"configs,omitempty"`
	Refs          map[string]string  `json:"refs,omitempty"`
	Schemas       map[string]string  `json:"schemas,omitempty"`
	Metadata      map[string]any     `json:"metadata,omitempty"`
}

// {"責務":{"ModRef":"Projectが選んだMODを表す（id・版・許可する権限）"},
//
//	"フィールド":{"ID":"MODのid","Version":"版","Digest":"パッケージの要約（任意・未検査）","Permissions":"許可する権限"}}
type ModRef struct {
	ID          string   `json:"id"`
	Version     string   `json:"version"`
	Digest      string   `json:"digest,omitempty"`
	Permissions []string `json:"permissions,omitempty"`
}

// {"責務":{"Binding":"能力名を提供するMODの動作を表す"},"フィールド":{"Mod":"MODのid","Action":"動作名","Defaults":"呼出の既定の入力（呼出の入力が優先）"}}
type Binding struct {
	Mod      string         `json:"mod"`
	Action   string         `json:"action"`
	Defaults map[string]any `json:"defaults,omitempty"`
}

// {"責務":{"Create":"Projectのフォルダを作り、空の project.json を書く"},
//
//	"処理":["フォルダを作る（既にあっても可）","project.json を検査して書く"],
//	"引数":{"dir":"Projectのフォルダ","id":"Projectのid","name":"表示名"},
//	"戻り値":{"p":"作成したProject"},"エラー":{"error":"書けない、またはidが空"}}
func Create(dir, id, name string) (*Project, error) {
	p := &Project{
		Dir:           dir,
		Format:        FormatName,
		FormatVersion: FormatVersion,
		ID:            id,
		Name:          name,
		Entrypoints:   map[string]string{},
	}
	if err := p.check(); err != nil {
		return nil, err
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return nil, err
	}
	if err := p.Save(); err != nil {
		return nil, err
	}
	return p, nil
}

// {"責務":{"Open":"Projectのフォルダから project.json を読み、検査する"},
//
//	"処理":["project.json を読む","形式名と版を確かめる","入口・設定・参照のファイルが存在するかを確かめる"],
//	"引数":{"dir":"Projectのフォルダ"},"戻り値":{"p":"開いたProject"},
//	"エラー":{"ErrInvalid":"形式が違う、必須欄が無い","error":"読めない"}}
func Open(dir string) (*Project, error) {
	data, err := os.ReadFile(filepath.Join(dir, fileName))
	if err != nil {
		return nil, err
	}
	var p Project
	if err := json.Unmarshal(data, &p); err != nil {
		return nil, fmt.Errorf("%w: JSONとして読めません: %v", ErrInvalid, err)
	}
	p.Dir = dir
	if err := p.check(); err != nil {
		return nil, err
	}
	for _, rel := range p.referencedFiles() {
		if _, err := os.Stat(filepath.Join(dir, rel)); err != nil {
			return nil, fmt.Errorf("%w: 参照先 %s がありません", ErrInvalid, rel)
		}
	}
	return &p, nil
}

// {"責務":{"Save":"project.json を一時ファイル経由で書き換える（途中で壊れないように）"},
//
//	"処理":["検査する","一時ファイルに書く","名前を変えて置き換える"],
//	"エラー":{"ErrInvalid":"検査に通らない","error":"書けない"}}
func (p *Project) Save() error {
	if err := p.check(); err != nil {
		return err
	}
	data, err := json.MarshalIndent(p, "", "  ")
	if err != nil {
		return err
	}
	data = append(data, '\n')
	tmp := filepath.Join(p.Dir, fileName+".tmp")
	if err := os.WriteFile(tmp, data, 0o644); err != nil {
		return err
	}
	return os.Rename(tmp, filepath.Join(p.Dir, fileName))
}

// {"責務":{"LoadFlow":"入口の名前に対応するFlowを読み、検査する"},
//
//	"処理":["入口の名前からファイルを引く","Flowとして読む（検査つき）"],
//	"引数":{"entry":"入口の名前（例: default）"},"戻り値":{"f":"Flow"},
//	"エラー":{"error":"入口が無い、またはFlowの誤り"}}
func (p *Project) LoadFlow(entry string) (flow.Flow, error) {
	rel, ok := p.Entrypoints[entry]
	if !ok {
		return flow.Flow{}, fmt.Errorf("入口 %q がありません", entry)
	}
	data, err := os.ReadFile(filepath.Join(p.Dir, rel))
	if err != nil {
		return flow.Flow{}, err
	}
	f, err := flow.Parse(data)
	if err != nil {
		return flow.Flow{}, err
	}
	if err := p.resolveFlowRefs(&f, []string{filepath.Clean(rel)}); err != nil {
		return flow.Flow{}, err
	}
	return f, nil
}

// {"責務":{"Bind":"プロジェクトが選んだ能力の提供者を、Coreのhostへ登録する"},
//
//	"処理":["能力ごとに束縛する"],"引数":{"h":"Coreのhost"},"エラー":{"error":"提供者が登録されていない・能力を提供しない"}}
func (p *Project) Bind(h *host.Host) error {
	for capability, b := range p.Capabilities {
		if err := h.Bind(capability, b.Mod); err != nil {
			return err
		}
		if len(b.Defaults) > 0 {
			h.BindDefaults(capability, b.Defaults)
		}
	}
	return nil
}

// {"責務":{"check":"project.json の必須欄と値を確かめる"},
//
//	"処理":["形式名と版を確かめる","idを確かめる","各能力の提供者が空でないかを確かめる"],
//	"戻り値":{"err":"問題がなければnil"},"エラー":{"ErrInvalid":"問題あり"}}
func (p *Project) check() error {
	if p.Format != FormatName || p.FormatVersion != FormatVersion {
		return fmt.Errorf("%w: format は %q、format_version は %d が必要です", ErrInvalid, FormatName, FormatVersion)
	}
	if p.ID == "" {
		return fmt.Errorf("%w: id は必須です", ErrInvalid)
	}
	for name, b := range p.Capabilities {
		if b.Mod == "" || b.Action == "" {
			return fmt.Errorf("%w: 能力 %q の mod と action が必要です", ErrInvalid, name)
		}
	}
	return nil
}

// {"責務":{"referencedFiles":"project.json が指すファイルの相対パスを、一覧にする"},
//
//	"戻り値":{"paths":"入口・設定・参照・スキーマのファイル"}}
func (p *Project) referencedFiles() []string {
	var paths []string
	for _, m := range []map[string]string{p.Entrypoints, p.Configs, p.Refs, p.Schemas} {
		for _, rel := range m {
			paths = append(paths, rel)
		}
	}
	return paths
}
