// Package protocol は、CoreとMODの間のMOD Protocol v1（stdio + NDJSON）のメッセージを扱う。
// 設計: docs/mod-protocol-v1.md
package protocol

import (
	"encoding/json"
	"errors"
	"fmt"
)

// 対応する protocol のバージョン。Coreは主版1の仕様で話す。
const Version = "1.0"

// メッセージ種別。仕様の "type" 欄の値と一致させる。
const (
	TypeHello       = "hello"
	TypeInvoke      = "invoke"
	TypeEvent       = "event"
	TypeResult      = "result"
	TypeError       = "error"
	TypeCancel      = "cancel"
	TypeCancelled   = "cancelled"
	TypeCall        = "call"
	TypeCallResult  = "call_result"
	TypeCallError   = "call_error"
	TypeShutdown    = "shutdown"
	TypeShutdownAck = "shutdown_ack"
)

// {"責務":{"Message":"1行のNDJSONメッセージを、種別に関係なく保持する"},
//
//	"処理":["種別と共通の欄を持つ","種別ごとの欄はRawMessageのまま残す"],
//	"フィールド":{"Type":"種別","ID":"要求・呼出の識別子","Parent":"呼出元の識別子",
//	  "Action":"実行する動作名","Input":"入力（不透明）","Output":"結果（不透明）",
//	  "Event":"イベント名","Data":"イベントの内容（不透明）","Error":"エラーの内容",
//	  "Target":"呼出先の指定","Protocols":"hello で示す対応版の一覧","Protocol":"選んだ版",
//	  "Core":"Coreの情報","Mod":"MODの情報（id・version）"},
//	"副作用":"なし","補足":"不透明な欄はCoreが中身を解釈しない（仕様どおり）"}
type Message struct {
	Type      string          `json:"type"`
	ID        string          `json:"id,omitempty"`
	Parent    string          `json:"parent,omitempty"`
	Action    string          `json:"action,omitempty"`
	Input     json.RawMessage `json:"input,omitempty"`
	Output    json.RawMessage `json:"output,omitempty"`
	Event     string          `json:"event,omitempty"`
	Data      json.RawMessage `json:"data,omitempty"`
	Error     *Error          `json:"error,omitempty"`
	Target    *Target         `json:"target,omitempty"`
	Protocols []string        `json:"protocols,omitempty"`
	Protocol  string          `json:"protocol,omitempty"`
	Core      *Identity       `json:"core,omitempty"`
	Mod       *Identity       `json:"mod,omitempty"`
}

// {"責務":{"Identity":"CoreまたはMODの識別子と版を表す"},
//
//	"フィールド":{"ID":"識別子（例: official.file）","Version":"版（例: 0.1.0）"}}
type Identity struct {
	ID      string `json:"id,omitempty"`
	Version string `json:"version,omitempty"`
}

// {"責務":{"Error":"誤りの内容を表す（仕様のerror欄）"},
//
//	"フィールド":{"Code":"誤りの符号","Message":"利用者向けの説明","Details":"補足（不透明）"}}
type Error struct {
	Code    string          `json:"code"`
	Message string          `json:"message"`
	Details json.RawMessage `json:"details,omitempty"`
}

// {"責務":{"Target":"MOD間呼出の呼出先を表す（capabilityかmod+action）"},
//
//	"フィールド":{"Capability":"能力名","Mod":"MOD名","Action":"動作名"}}
type Target struct {
	Capability string `json:"capability,omitempty"`
	Mod        string `json:"mod,omitempty"`
	Action     string `json:"action,omitempty"`
}

// {"責務":{"ParseMessage":"1行のJSONを、Messageとして読み、種別の検査をする"},
//
//	"処理":["JSONとして読む","種別が空なら誤り","種別ごとの必須欄を検査する"],
//	"引数":{"line":"1行分のJSON（末尾の改行は含まない）"},
//	"戻り値":{"msg":"検査を通ったメッセージ"},
//	"エラー":{"ErrInvalidMessage":"JSONとして不正、または必須欄が無い"}}
func ParseMessage(line []byte) (Message, error) {
	var m Message
	if err := json.Unmarshal(line, &m); err != nil {
		return Message{}, fmt.Errorf("%w: JSONとして読めません: %v", ErrInvalidMessage, err)
	}
	if err := m.validate(); err != nil {
		return Message{}, err
	}
	return m, nil
}

// {"責務":{"Encode":"メッセージを1行のJSON（末尾に改行）にする"},
//
//	"処理":["種別を検査する","JSONにして改行を付ける"],
//	"戻り値":{"line":"改行付きの1行"},"エラー":{"ErrInvalidMessage":"検査に通らない"}}
func (m Message) Encode() ([]byte, error) {
	if err := m.validate(); err != nil {
		return nil, err
	}
	b, err := json.Marshal(m)
	if err != nil {
		return nil, fmt.Errorf("%w: %v", ErrInvalidMessage, err)
	}
	return append(b, '\n'), nil
}

// ErrInvalidMessage は、仕様に合わないメッセージを表す。
var ErrInvalidMessage = errors.New("protocol: 不正なメッセージ")

// {"責務":{"validate":"種別ごとの必須欄が揃っているかを確かめる"},
//
//	"処理":["種別が空でないことを確かめる","既知の種別なら必須欄を確かめる","未知の種別は誤りにする"],
//	"戻り値":{"err":"問題がなければnil"},"エラー":{"ErrInvalidMessage":"必須欄が無い、または未知の種別"}}
func (m Message) validate() error {
	need := func(ok bool, what string) error {
		if !ok {
			return fmt.Errorf("%w: %s（種別 %q）", ErrInvalidMessage, what, m.Type)
		}
		return nil
	}
	switch m.Type {
	case TypeHello:
		// 送る側（Core）は protocols、返す側（MOD）は protocol を持つ。どちらも空は誤り。
		return need(len(m.Protocols) > 0 || m.Protocol != "", "protocols か protocol が必要")
	case TypeInvoke:
		return need(m.ID != "" && m.Action != "", "id と action が必要")
	case TypeEvent:
		return need(m.ID != "" && m.Event != "", "id と event が必要")
	case TypeResult, TypeCancelled, TypeCallResult:
		return need(m.ID != "", "id が必要")
	case TypeError, TypeCallError:
		return need(m.ID != "" && m.Error != nil && m.Error.Code != "", "id と error.code が必要")
	case TypeCancel:
		return need(m.ID != "", "id が必要")
	case TypeCall:
		return need(m.ID != "" && m.Target != nil, "id と target が必要")
	case TypeShutdown, TypeShutdownAck:
		return nil
	case "":
		return fmt.Errorf("%w: type が空です", ErrInvalidMessage)
	default:
		return fmt.Errorf("%w: 未知の種別 %q", ErrInvalidMessage, m.Type)
	}
}
