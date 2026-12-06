package project

import (
	"fmt"
	"os"
	"path/filepath"
	"sort"

	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/manifest"
)

// {"責務":{"Found":"見つかったMODパッケージを表す"},
//
//	"フィールド":{"Dir":"パッケージのフォルダ","Manifest":"mod.jsonの内容"}}
type Found struct {
	Dir      string
	Manifest manifest.Manifest
}

// {"責務":{"ModRoots":"Projectが MOD を探す場所を、優先順位の高い順に返す"},
//
//	"処理":["Project内の packages/mods を最初に置く","利用者のMOD置き場と公式MODの場所を後ろに続ける（空は除く）"],
//	"引数":{"userDir":"利用者のMOD置き場（空可）","officialDir":"同梱の公式MOD（空可）"},
//	"戻り値":{"roots":"探す場所の一覧（優先順）"},
//	"補足":"docs/mod-package-v1.md の探す順（project → 利用者 → 公式）に従う"}
func (p *Project) ModRoots(userDir, officialDir string) []string {
	roots := []string{filepath.Join(p.Dir, "packages", "mods")}
	for _, d := range []string{userDir, officialDir} {
		if d != "" {
			roots = append(roots, d)
		}
	}
	return roots
}

// {"責務":{"Discover":"場所の一覧を優先順に見て、mod.json のあるフォルダを集める（同じidは先の場所を採る）"},
//
//	"処理":["各場所の直下のフォルダを、名前順に見る","mod.jsonが読めて検査を通ったものを採る","同じidが既にあれば捨てる（優先順位）"],
//	"引数":{"roots":"探す場所（優先順）"},"戻り値":{"found":"採用したMODの一覧"},
//	"補足":"場所が無いものは飛ばす。mod.jsonが不正なフォルダは、誤りとして返す"}
func Discover(roots ...string) ([]Found, error) {
	seen := map[string]bool{}
	var out []Found
	for _, root := range roots {
		entries, err := os.ReadDir(root)
		if os.IsNotExist(err) {
			continue
		}
		if err != nil {
			return nil, err
		}
		names := make([]string, 0, len(entries))
		for _, e := range entries {
			if e.IsDir() {
				names = append(names, e.Name())
			}
		}
		sort.Strings(names)
		for _, name := range names {
			dir := filepath.Join(root, name)
			if _, err := os.Stat(filepath.Join(dir, "mod.json")); os.IsNotExist(err) {
				continue
			}
			m, err := manifest.Load(dir)
			if err != nil {
				return nil, fmt.Errorf("%s: %w", dir, err)
			}
			if seen[m.ID] {
				continue
			}
			seen[m.ID] = true
			out = append(out, Found{Dir: dir, Manifest: m})
		}
	}
	return out, nil
}

// {"責務":{"RegisterAll":"見つかったMODを、Coreのhostへ登録する"},
//
//	"処理":["各MODを登録する"],"引数":{"h":"Coreのhost","found":"見つかったMOD"},"エラー":{"error":"登録の失敗"}}
func RegisterAll(h *host.Host, found []Found) error {
	for _, f := range found {
		if _, err := h.Register(f.Dir); err != nil {
			return err
		}
	}
	return nil
}
