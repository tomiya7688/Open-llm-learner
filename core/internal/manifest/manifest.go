// Package manifest は、MODパッケージの mod.json を読み、必須欄を検査する。
// 設計: docs/mod-package-v1.md
package manifest

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// 対応する manifest の形式名と版。
const (
	FormatName    = "open-llm-learner.mod"
	FormatVersion = "1"
)

// {"責務":{"Manifest":"mod.jsonの内容を表す"},
//
//	"フィールド":{"Format":"形式名","FormatVersion":"形式の版","ID":"MODのid","Name":"表示名","Version":"MODの版",
//	  "Protocol":"要求するMODプロトコルの版","Entry":"起動方法","Concurrency":"serial か parallel",
//	  "Permissions":"要求する権限","Provides":"動作名→動作の定義","Dependencies":"依存するMOD"}}
type Manifest struct {
	Format        string            `json:"format"`
	FormatVersion string            `json:"format_version"`
	ID            string            `json:"id"`
	Name          string            `json:"name,omitempty"`
	Version       string            `json:"version"`
	Protocol      string            `json:"protocol"`
	Entry         Entry             `json:"entry"`
	Concurrency   string            `json:"concurrency,omitempty"`
	Permissions   []string          `json:"permissions,omitempty"`
	Provides      map[string]Action `json:"provides"`
	Dependencies  []Dependency      `json:"dependencies,omitempty"`
}

// {"責務":{"Entry":"MODの起動方法を表す"},"フィールド":{"Command":"実行ファイル（パッケージ内の相対パス）または mod:// 参照","Args":"引数"}}
type Entry struct {
	Command string   `json:"command"`
	Args    []string `json:"args,omitempty"`
}

// {"責務":{"Action":"MODが提供する動作の定義を表す"},
//
//	"フィールド":{"Capability":"能力名（同じ能力の提供者は複数可）","Title":"表示名","Description":"説明",
//	  "InputSchema":"入力のスキーマのパス","OutputSchema":"出力のスキーマのパス"}}
type Action struct {
	Capability   string `json:"capability"`
	Title        string `json:"title,omitempty"`
	Description  string `json:"description,omitempty"`
	InputSchema  string `json:"input_schema,omitempty"`
	OutputSchema string `json:"output_schema,omitempty"`
}

// {"責務":{"Dependency":"依存するMODの指定を表す"},"フィールド":{"ID":"MODのid","Version":"版の範囲（例: >=0.1.0 <1.0.0）"}}
type Dependency struct {
	ID      string `json:"id"`
	Version string `json:"version,omitempty"`
}

// ErrInvalid は、mod.json が仕様に合わないことを表す。
var ErrInvalid = errors.New("manifest: 不正な mod.json")

// {"責務":{"Parse":"JSONのバイト列を Manifest にし、必須欄と値を検査する"},
//
//	"処理":["JSONとして読む","形式名と版を確かめる","必須欄を確かめる","concurrencyの既定値を入れる","権限の書式を確かめる"],
//	"引数":{"data":"mod.jsonの内容"},"戻り値":{"m":"検査を通った Manifest"},
//	"エラー":{"ErrInvalid":"JSONとして不正、または必須欄・値が仕様と違う"}}
func Parse(data []byte) (Manifest, error) {
	var m Manifest
	if err := json.Unmarshal(data, &m); err != nil {
		return Manifest{}, fmt.Errorf("%w: JSONとして読めません: %v", ErrInvalid, err)
	}
	if err := m.check(); err != nil {
		return Manifest{}, err
	}
	return m, nil
}

// {"責務":{"Load":"パッケージのフォルダから mod.json を読み、検査する"},
//
//	"引数":{"dir":"MODパッケージのフォルダ"},"戻り値":{"m":"Manifest"},"エラー":{"ErrInvalid":"内容が不正","os":"読めない"}}
func Load(dir string) (Manifest, error) {
	data, err := os.ReadFile(filepath.Join(dir, "mod.json"))
	if err != nil {
		return Manifest{}, err
	}
	return Parse(data)
}

// {"責務":{"check":"必須欄と値の範囲を確かめ、既定値を入れる"},
//
//	"処理":["形式名と形式の版","id・version・protocol・entry.commandの有無","providesの各動作の能力名","concurrencyの値","権限の書式"],
//	"戻り値":{"err":"問題がなければnil"},"エラー":{"ErrInvalid":"問題あり（何が違うかを含む）"}}
func (m *Manifest) check() error {
	fail := func(format string, args ...any) error {
		return fmt.Errorf("%w: "+format, append([]any{ErrInvalid}, args...)...)
	}
	if m.Format != FormatName {
		return fail("format は %q が必要です", FormatName)
	}
	if m.FormatVersion != FormatVersion {
		return fail("format_version は %q が必要です", FormatVersion)
	}
	if m.ID == "" || m.Version == "" || m.Protocol == "" {
		return fail("id・version・protocol は必須です")
	}
	if m.Entry.Command == "" {
		return fail("entry.command は必須です")
	}
	if m.Provides == nil {
		return fail("provides は必須です（空でも可）")
	}
	for name, a := range m.Provides {
		if a.Capability == "" {
			return fail("動作 %q に capability がありません", name)
		}
	}
	switch m.Concurrency {
	case "":
		m.Concurrency = "serial" // 仕様の既定
	case "serial", "parallel":
	default:
		return fail("concurrency は serial か parallel です（%q）", m.Concurrency)
	}
	for _, p := range m.Permissions {
		if p == "" || strings.ContainsAny(p, " \t\n") {
			return fail("権限の書式が不正です（%q）", p)
		}
	}
	return nil
}
