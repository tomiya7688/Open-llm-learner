// Package bench は、ベンチマークの定義（問題と採点）を読み、能力を呼んで採点し、結果を記録する。
// 設計: docs/benchmark-v1-draft.md
package bench

import (
	"encoding/json"
	"fmt"
	"os"
	"regexp"
	"strings"
)

// 対応するベンチマーク定義の形式名と版。
const (
	FormatName    = "open-llm-learner.benchmark"
	FormatVersion = "1"
)

// 採点の方法の種類。
const (
	ExpectContains = "contains"
	ExpectEquals   = "equals"
	ExpectRegex    = "regex"
	// not_contains は、答えが基準の語句を含まないことを求める（禁止語句の確認）。
	ExpectNotContains = "not_contains"
	// judge は、判定用のモデル（判定の能力）に答えが基準を満たすかを判定させる。value は採点の基準（日本語の文）。
	ExpectJudge = "judge"
)

// {"責務":{"Suite":"ベンチマークの定義（問題の一覧と採点の方法）を表す"},
//
//	"フィールド":{"Format":"形式名","FormatVersion":"形式の版","ID":"定義のid","Name":"表示名",
//	  "Params":"全問題に共通の生成パラメータ（temperature など）","Cases":"問題の一覧"}}
type Suite struct {
	Format        string         `json:"format"`
	FormatVersion string         `json:"format_version"`
	ID            string         `json:"id"`
	Name          string         `json:"name,omitempty"`
	Params        map[string]any `json:"params,omitempty"`
	Cases         []Case         `json:"cases"`
}

// {"責務":{"Case":"1つの問題（会話と期待する答え）を表す"},
//
//	"フィールド":{"ID":"問題の名前（定義の中で一意）","Messages":"会話（role と content）","Expect":"採点の方法"}}
type Case struct {
	ID       string    `json:"id"`
	Messages []Message `json:"messages"`
	Expect   Expect    `json:"expect"`
}

// {"責務":{"Message":"会話の1件を表す"},"フィールド":{"Role":"役割（user・system・assistant）","Content":"内容"}}
type Message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

// {"責務":{"Expect":"採点の方法と基準の値を表す"},"フィールド":{"Type":"contains・not_contains・equals・regex・judge","Value":"基準の値"}}
type Expect struct {
	Type  string `json:"type"`
	Value string `json:"value"`
}

// {"責務":{"Parse":"定義のJSONを読み、検査して Suite にする"},
//
//	"処理":["JSONとして読む","形式名と版を確かめる","問題の内容を確かめる（Validate）"],
//	"引数":{"data":"定義の内容"},"戻り値":{"s":"検査を通った定義"},
//	"エラー":{"error":"JSONの誤り、または検査の誤り"}}
func Parse(data []byte) (Suite, error) {
	var s Suite
	if err := json.Unmarshal(data, &s); err != nil {
		return Suite{}, fmt.Errorf("ベンチマーク定義として読めません: %w", err)
	}
	if err := s.Validate(); err != nil {
		return Suite{}, err
	}
	return s, nil
}

// {"責務":{"Load":"ファイルのベンチマーク定義を読み、検査する"},
//
//	"引数":{"path":"定義のファイル"},"戻り値":{"s":"検査を通った定義"},"エラー":{"error":"読めない、または検査の誤り"}}
func Load(path string) (Suite, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return Suite{}, err
	}
	return Parse(data)
}

// {"責務":{"Validate":"定義の形式・問題の必須欄・採点の方法が仕様に合うかを確かめる"},
//
//	"処理":["形式名と版を確かめる","定義のidが空でないかを見る","問題が1つ以上あり、問題のidが空でなく重複しないかを見る",
//	  "会話が1件以上あり、採点の種類と基準の値が有効かを見る（正規表現は成り立つかも見る）"],
//	"戻り値":{"err":"問題がなければnil"},"エラー":{"error":"問題の内容（問題のidを含む）"}}
func (s Suite) Validate() error {
	if s.Format != FormatName || s.FormatVersion != FormatVersion {
		return fmt.Errorf("format は %q、format_version は %q が必要です", FormatName, FormatVersion)
	}
	if s.ID == "" {
		return fmt.Errorf("定義の id が必要です")
	}
	if len(s.Cases) == 0 {
		return fmt.Errorf("問題が1つ以上必要です")
	}
	seen := map[string]bool{}
	for _, c := range s.Cases {
		if c.ID == "" {
			return fmt.Errorf("問題の id が空です")
		}
		if seen[c.ID] {
			return fmt.Errorf("問題 %q の id が重複しています", c.ID)
		}
		seen[c.ID] = true
		if len(c.Messages) == 0 {
			return fmt.Errorf("問題 %q: messages が必要です", c.ID)
		}
		switch c.Expect.Type {
		case ExpectContains, ExpectEquals, ExpectNotContains, ExpectJudge:
		case ExpectRegex:
			if _, err := regexp.Compile(c.Expect.Value); err != nil {
				return fmt.Errorf("問題 %q: 正規表現が不正です: %w", c.ID, err)
			}
		default:
			return fmt.Errorf("問題 %q: 採点の種類 %q は使えません", c.ID, c.Expect.Type)
		}
		if c.Expect.Value == "" {
			return fmt.Errorf("問題 %q: 採点の基準の value が必要です", c.ID)
		}
	}
	return nil
}

// {"責務":{"Evaluate":"答えが採点の基準を満たすかを判定する"},
//
//	"処理":["contains は部分一致、not_contains は部分一致しないこと、equals は前後の空白を除いて完全一致、regex は正規表現で判定する"],
//	"引数":{"e":"採点の方法","output":"モデルの答え"},"戻り値":{"passed":"合格か","reason":"判定の理由（短い説明）"}}
func Evaluate(e Expect, output string) (bool, string) {
	switch e.Type {
	case ExpectContains:
		if strings.Contains(output, e.Value) {
			return true, "基準の語句を含みます"
		}
		return false, fmt.Sprintf("基準の語句 %q を含みません", e.Value)
	case ExpectNotContains:
		if !strings.Contains(output, e.Value) {
			return true, "基準の語句を含みません"
		}
		return false, fmt.Sprintf("基準の語句 %q を含みます", e.Value)
	case ExpectEquals:
		if strings.TrimSpace(output) == e.Value {
			return true, "基準と一致します"
		}
		return false, "基準と一致しません"
	case ExpectRegex:
		re, err := regexp.Compile(e.Value)
		if err != nil {
			return false, "正規表現が不正です"
		}
		if re.MatchString(output) {
			return true, "正規表現に一致します"
		}
		return false, "正規表現に一致しません"
	}
	return false, "採点の種類が不明です"
}
