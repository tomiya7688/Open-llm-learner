package project

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
)

// {"責務":{"RestoreSave":"タスクの履歴の保存を、現在の保存として戻す（現在の保存は先に履歴へ移すので失わない）"},
//
//	"処理":["名前がこのタスクの履歴の一覧にあるかを確かめる","履歴の保存を読み、形式とタスクの名前を確かめる",
//	  "現在の保存があれば ArchiveSave で履歴へ移す","履歴の内容を一時ファイル経由で saves/<id>.json に書く（履歴のファイルは残す）"],
//	"引数":{"id":"タスクの識別子","name":"履歴のファイル名（ListSaveHistory の値）"},
//	"戻り値":{"archived":"移した現在の保存の場所（無ければ空）","err":"誤り"},
//	"エラー":{"ErrInvalid":"識別子の形が違う・名前がこのタスクの履歴に無い・保存の形式かタスクが違う"},
//	"副作用":"saves/ を書き換える（現在の保存が履歴へ移る）。実行記録 runs/ は触らない",
//	"補足":"途中で失敗しても、現在の保存は履歴に残る（失われない）"}
func (p *Project) RestoreSave(id, name string) (string, error) {
	names, err := p.ListSaveHistory(id)
	if err != nil {
		return "", err
	}
	if !contains(names, name) {
		return "", fmt.Errorf("%w: %q はタスク %q の履歴にありません", ErrInvalid, name, id)
	}
	data, err := os.ReadFile(filepath.Join(p.Dir, savesDir, historyDir, name))
	if err != nil {
		return "", err
	}
	var s Save
	if err := json.Unmarshal(data, &s); err != nil {
		return "", fmt.Errorf("%w: 履歴の保存をJSONとして読めません: %v", ErrInvalid, err)
	}
	if s.Format != SaveFormat || s.FormatVersion != SaveFormatVersion || s.Task != id {
		return "", fmt.Errorf("%w: 履歴の保存の形式かタスクが違います", ErrInvalid)
	}
	archived, existed, err := p.ArchiveSave(id)
	if err != nil {
		return "", err
	}
	// 一時ファイルに書いてから名前を変える（途中で壊れた保存を残さない）。
	dst := p.savePath(id)
	tmp := dst + ".tmp"
	if err := os.WriteFile(tmp, data, 0o644); err != nil {
		return "", err
	}
	if err := os.Rename(tmp, dst); err != nil {
		return "", err
	}
	if !existed {
		return "", nil
	}
	return archived, nil
}

// {"責務":{"contains":"文字列の一覧に、その語があるかを返す"},
//
//	"引数":{"list":"一覧","s":"探す語"},"戻り値":{"ok":"あればtrue"}}
func contains(list []string, s string) bool {
	for _, x := range list {
		if x == s {
			return true
		}
	}
	return false
}
