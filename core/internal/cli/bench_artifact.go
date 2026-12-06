package cli

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// {"責務":{"loadArtifact":"モデルのプリセットから、成果物の id と要約（基底モデルの sha256）を読む（学習の成果物を結果と対応づけるため）"},
//
//	"処理":["プリセットの JSON を読み、id と base_model.sha256 を取り出す","sha256 は文字列か文字列の配列で、配列は順に + でつないで1つの要約にする","id か sha256 が無ければ誤りにする"],
//	"引数":{"path":"モデルのプリセットのファイル"},
//	"戻り値":{"id":"成果物の id（プリセットの id）","digest":"成果物の要約","err":"読めない・id や sha256 が無い時の誤り（絶対パスは出さない）"},
//	"補足":"基底モデルは再配布しない。ここでは取得元の sha256 で同じモデルかを確かめる"}
func loadArtifact(path string) (id, digest string, err error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return "", "", fmt.Errorf("モデルのプリセットを読めません（%s）", filepath.Base(path))
	}
	var pr struct {
		ID        string `json:"id"`
		BaseModel struct {
			SHA256 json.RawMessage `json:"sha256"`
		} `json:"base_model"`
	}
	if err := json.Unmarshal(data, &pr); err != nil {
		return "", "", fmt.Errorf("モデルのプリセットの形式が違います（%s）: %v", filepath.Base(path), err)
	}
	if pr.ID == "" {
		return "", "", fmt.Errorf("モデルのプリセットに id がありません（%s）", filepath.Base(path))
	}
	var one string
	var many []string
	switch {
	case json.Unmarshal(pr.BaseModel.SHA256, &one) == nil && one != "":
		digest = one
	case json.Unmarshal(pr.BaseModel.SHA256, &many) == nil && len(nonEmpty(many)) > 0:
		digest = strings.Join(nonEmpty(many), "+")
	default:
		return "", "", fmt.Errorf("モデルのプリセットに base_model.sha256 がありません（%s）", filepath.Base(path))
	}
	return pr.ID, digest, nil
}

// {"責務":{"nonEmpty":"文字列の並びから空の要素を除く（sha256 の配列に空が混じっても、空の要約を作らないため）"},
//
//	"引数":{"xs":"文字列の並び"},"戻り値":{"out":"空でない要素だけの並び"}}
func nonEmpty(xs []string) []string {
	var out []string
	for _, x := range xs {
		if x != "" {
			out = append(out, x)
		}
	}
	return out
}
