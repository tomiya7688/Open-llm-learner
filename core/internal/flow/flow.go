// Package flow は、Flow（ノード・エッジ）のJSONを読み、検査し、実行する。
// 設計: docs/flow-v1-draft.md
// 対応範囲: start・end・mod・branch・loop・set・get、データのエッジと順序のエッジ、ノードごとのタイムアウトと取消し。
// サブフロー（flow.call）・再試行・エラー経路は後の単位で扱う。
package flow

import (
	"encoding/json"
	"fmt"
	"strings"
)

// 対応する Flow の形式名と版。
const (
	FormatName    = "open-llm-learner.flow"
	FormatVersion = "1"
)

// ノードの種類。
const (
	TypeStart  = "start"
	TypeEnd    = "end"
	TypeMod    = "mod"
	TypeBranch = "branch"
	TypeLoop   = "loop"
	TypeCall   = "call"
	TypeAnd    = "and"
	TypeOr     = "or"
	TypeNot    = "not"
	TypeSet    = "set"
	TypeGet    = "get"
)

// ループの回数の上限（仕様の有限の保護）。これを超える max_iterations は拒否する。
const maxIterationsLimit = 1000

// 分岐の比較演算子（仕様の一覧）。AND・OR・NOT は後の単位で扱う。
var branchOps = map[string]bool{
	"==": true, "!=": true, ">": true, ">=": true, "<": true, "<=": true,
	"exists": true, "empty": true, "truthy": true,
}

// {"責務":{"Flow":"Flowの定義（JSON）を表す"},
//
//	"フィールド":{"Format":"形式名","FormatVersion":"形式の版","Nodes":"ノードの一覧","Edges":"エッジの一覧"}}
type Flow struct {
	Format        string `json:"format"`
	FormatVersion string `json:"format_version"`
	Nodes         []Node `json:"nodes"`
	Edges         []Edge `json:"edges"`
}

// {"責務":{"Node":"Flowの実行単位を表す"},
//
//	"フィールド":{"ID":"ノードの名前（ドットを含まない）","Type":"start・end・mod・branch",
//	  "Mod":"modノードの対象MOD","Action":"modノードの動作","Capability":"modノードの対象の能力名（mod・actionの代わり）","Key":"set・getが使う状態の名前","Inputs":"固定の入力（エッジの値で上書きされる）",
//	  "Op":"branchの比較演算子","Compare":"branchの比較する値","After":"データ以外の順序の依存",
//	  "TimeoutMS":"ノードの制限時間（ミリ秒、0は無制限）","Retry":"mod の再試行の設定（無ければ再試行しない）","FlowRef":"call の外部Flowの参照先（Projectの中のファイル）"}}
type Node struct {
	ID            string         `json:"id"`
	Type          string         `json:"type"`
	Mod           string         `json:"mod,omitempty"`
	Capability    string         `json:"capability,omitempty"`
	Action        string         `json:"action,omitempty"`
	Key           string         `json:"key,omitempty"`
	Inputs        map[string]any `json:"inputs,omitempty"`
	Op            string         `json:"op,omitempty"`
	Compare       any            `json:"compare,omitempty"`
	After         []string       `json:"after,omitempty"`
	TimeoutMS     int            `json:"timeout_ms,omitempty"`
	Retry         *Retry         `json:"retry,omitempty"`
	Body          *Flow          `json:"body,omitempty"`
	FlowRef       string         `json:"flow,omitempty"`
	MaxIterations int            `json:"max_iterations,omitempty"`
	Until         *Condition     `json:"until,omitempty"`
}

// {"責務":{"Condition":"loopの終了条件（状態の項目と比較）を表す"},
//
//	"フィールド":{"Key":"状態の項目名","Op":"比較演算子","Compare":"比べる値"}}
type Condition struct {
	Key     string `json:"key"`
	Op      string `json:"op"`
	Compare any    `json:"compare,omitempty"`
}

// {"責務":{"Edge":"あるノードの出力を、別のノードの入力へつなぐ"},
//
//	"フィールド":{"From":"「ノード.出力名」","To":"「ノード.入力名」"}}
type Edge struct {
	From string `json:"from"`
	To   string `json:"to"`
}

// {"責務":{"ref":"「ノード.項目」の文字列を、ノード名と項目名に分ける"},
//
//	"処理":["ドットで分ける（ドットは1つだけ）","空なら誤り"],
//	"引数":{"s":"「ノード.項目」"},"戻り値":{"node":"ノード名","port":"項目名"},
//	"エラー":{"error":"形式が違う"}}
func ref(s string) (string, string, error) {
	node, port, ok := strings.Cut(s, ".")
	if !ok || node == "" || port == "" || strings.Contains(port, ".") {
		return "", "", fmt.Errorf("参照の形式が違います（「ノード.項目」が必要）: %q", s)
	}
	return node, port, nil
}

// {"責務":{"Parse":"JSONのバイト列をFlowにし、検査する"},
//
//	"処理":["JSONとして読む","形式名と版を確かめる","ノードの種類と必須欄を確かめる","エッジの参照先を確かめる","循環が無いかを確かめる"],
//	"引数":{"data":"Flowのファイルの内容"},"戻り値":{"f":"検査を通ったFlow"},
//	"エラー":{"error":"JSONの誤り、形式・必須欄・参照・循環の誤り"}}
func Parse(data []byte) (Flow, error) {
	var f Flow
	if err := json.Unmarshal(data, &f); err != nil {
		return Flow{}, fmt.Errorf("Flowとして読めません: %w", err)
	}
	if err := f.Validate(); err != nil {
		return Flow{}, err
	}
	return f, nil
}

// {"責務":{"Validate":"Flowの内容が仕様に合うかを確かめる"},
//
//	"処理":["形式名と版を確かめる","ノードのid・種類・必須欄を確かめる","エッジの参照と端子の種類を確かめる",
//	  "after の参照を確かめる","endノードが1つであることを確かめる","循環が無いことを確かめる"],
//	"戻り値":{"err":"問題がなければnil"},"エラー":{"error":"問題の内容（ノード名を含む）"}}
func (f *Flow) Validate() error {
	if f.Format != FormatName || f.FormatVersion != FormatVersion {
		return fmt.Errorf("format は %q、format_version は %q が必要です", FormatName, FormatVersion)
	}
	types := map[string]Node{}
	ends := 0
	for _, n := range f.Nodes {
		if n.ID == "" || strings.Contains(n.ID, ".") {
			return fmt.Errorf("ノードの id が不正です（空、またはドットを含む）: %q", n.ID)
		}
		if _, dup := types[n.ID]; dup {
			return fmt.Errorf("ノード %q が重複しています", n.ID)
		}
		types[n.ID] = n
		if n.Retry != nil {
			if err := validateRetry(n); err != nil {
				return err
			}
		}
		switch n.Type {
		case TypeStart:
		case TypeEnd:
			ends++
		case TypeMod:
			if n.Capability != "" {
				if n.Mod != "" || n.Action != "" {
					return fmt.Errorf("ノード %q: capability と mod・action は同時に指定できません", n.ID)
				}
			} else if n.Mod == "" || n.Action == "" {
				return fmt.Errorf("ノード %q: mod と action が必要です", n.ID)
			}
		case TypeBranch:
			if !branchOps[n.Op] {
				return fmt.Errorf("ノード %q: 比較演算子 %q は使えません", n.ID, n.Op)
			}
		case TypeLoop:
			if err := validateLoop(n); err != nil {
				return err
			}
		case TypeCall:
			if (n.Body == nil) == (n.FlowRef == "") {
				return fmt.Errorf("ノード %q: body か flow のどちらか一方が必要です", n.ID)
			}
			if n.Body != nil {
				if err := n.Body.Validate(); err != nil {
					return fmt.Errorf("ノード %q の body: %w", n.ID, err)
				}
			}
		case TypeAnd, TypeOr, TypeNot:
		case TypeSet, TypeGet:
			if n.Key == "" {
				return fmt.Errorf("ノード %q: key（状態の名前）が必要です", n.ID)
			}
		default:
			return fmt.Errorf("ノード %q: 未知の種類 %q", n.ID, n.Type)
		}
		if err := checkRefs(n.Inputs); err != nil {
			return fmt.Errorf("ノード %q の inputs: %w", n.ID, err)
		}
		if err := checkRefs(n.Compare); err != nil {
			return fmt.Errorf("ノード %q の compare: %w", n.ID, err)
		}
	}
	if ends != 1 {
		return fmt.Errorf("endノードは1つ必要です（現在 %d 個）", ends)
	}

	inputs := map[string]bool{} // 同じ入力へ2本以上のエッジが入るのを防ぐ
	for _, e := range f.Edges {
		fromNode, fromPort, err := ref(e.From)
		if err != nil {
			return err
		}
		toNode, toPort, err := ref(e.To)
		if err != nil {
			return err
		}
		src, ok := types[fromNode]
		if !ok {
			return fmt.Errorf("エッジの元のノード %q がありません", fromNode)
		}
		dst, ok := types[toNode]
		if !ok {
			return fmt.Errorf("エッジの先のノード %q がありません", toNode)
		}
		if src.Type == TypeBranch && fromPort != "true" && fromPort != "false" {
			return fmt.Errorf("分岐ノード %q の出力は true か false です（%q）", fromNode, fromPort)
		}
		if ports, ok := logicPorts[dst.Type]; ok && !hasPort(ports, toPort) {
			return fmt.Errorf("ノード %q（%s）の入力は %v だけです（%q）", toNode, dst.Type, ports, toPort)
		}
		if dst.Type == TypeBranch && toPort != "value" {
			return fmt.Errorf("分岐ノード %q の入力は value だけです（%q）", toNode, toPort)
		}
		if fromPort == PortError && !errorPortTypes[src.Type] {
			return fmt.Errorf("ノード %q（%s）には error の出力がありません", fromNode, src.Type)
		}
		if src.Type == TypeEnd {
			return fmt.Errorf("endノード %q からは出られません", fromNode)
		}
		if dst.Type == TypeStart {
			return fmt.Errorf("startノード %q へは入れません", toNode)
		}
		key := toNode + "." + toPort
		if inputs[key] {
			return fmt.Errorf("入力 %s に2本以上のエッジが入っています", key)
		}
		inputs[key] = true
	}
	for _, n := range f.Nodes {
		if ports, ok := logicPorts[n.Type]; ok {
			for k := range n.Inputs {
				if !hasPort(ports, k) {
					return fmt.Errorf("ノード %q（%s）の inputs %q は使えません", n.ID, n.Type, k)
				}
			}
		}
		for _, port := range logicPorts[n.Type] {
			if !inputs[n.ID+"."+port] {
				if _, fixed := n.Inputs[port]; !fixed {
					return fmt.Errorf("ノード %q: 入力 %s が必要です（エッジか inputs で与える）", n.ID, port)
				}
			}
		}
	}
	for _, n := range f.Nodes {
		for _, a := range n.After {
			if _, ok := types[a]; !ok {
				return fmt.Errorf("ノード %q の after に %q がありません", n.ID, a)
			}
		}
	}
	if cyc := f.cycle(); cyc != "" {
		return fmt.Errorf("循環があります（ノード %q）。ループは後の単位で扱います", cyc)
	}
	return nil
}

// {"責務":{"validateLoop":"loopノードの本体・回数の上限・終了条件を確かめる"},
//
//	"処理":["本体があり、本体のFlowを検査する","回数の上限が1以上・上限以内であることを確かめる","終了条件の項目名と演算子を確かめる"],
//	"引数":{"n":"loopノード"},"戻り値":{"err":"問題がなければnil"},"エラー":{"error":"本体・回数・終了条件の誤り"}}
func validateLoop(n Node) error {
	if n.Body == nil {
		return fmt.Errorf("ノード %q: body（本体のFlow）が必要です", n.ID)
	}
	if err := n.Body.Validate(); err != nil {
		return fmt.Errorf("ノード %q の本体: %w", n.ID, err)
	}
	if n.MaxIterations < 1 || n.MaxIterations > maxIterationsLimit {
		return fmt.Errorf("ノード %q: max_iterations は1以上%d以下が必要です（%d）", n.ID, maxIterationsLimit, n.MaxIterations)
	}
	if n.Until == nil || n.Until.Key == "" || !branchOps[n.Until.Op] {
		return fmt.Errorf("ノード %q: until（key と有効な op）が必要です", n.ID)
	}
	return nil
}

// {"責務":{"cycle":"依存（データと after）に循環があれば、そのノードの名前を返す"},
//
//	"処理":["入次数を数える","入次数0のノードを順に外す（Kahn法）","残ったノードの1つを返す"],
//	"戻り値":{"node":"循環に含まれるノード（無ければ空）"}}
func (f *Flow) cycle() string {
	indeg := map[string]int{}
	out := map[string][]string{}
	for _, n := range f.Nodes {
		indeg[n.ID] += 0
		for _, a := range n.After {
			out[a] = append(out[a], n.ID)
			indeg[n.ID]++
		}
	}
	for _, e := range f.Edges {
		from, _, _ := ref(e.From)
		to, _, _ := ref(e.To)
		out[from] = append(out[from], to)
		indeg[to]++
	}
	var queue []string
	for _, n := range f.Nodes {
		if indeg[n.ID] == 0 {
			queue = append(queue, n.ID)
		}
	}
	seen := 0
	for len(queue) > 0 {
		id := queue[0]
		queue = queue[1:]
		seen++
		for _, next := range out[id] {
			indeg[next]--
			if indeg[next] == 0 {
				queue = append(queue, next)
			}
		}
	}
	if seen == len(f.Nodes) {
		return ""
	}
	for _, n := range f.Nodes {
		if indeg[n.ID] > 0 {
			return n.ID
		}
	}
	return ""
}

// 再試行の回数の上限と、待ち時間の上限（ミリ秒）。
const (
	maxRetryLimit   = 10
	maxRetryDelayMS = 60000
)

// {"責務":{"Retry":"mod ノードの再試行の設定を表す"},
//
//	"フィールド":{"Max":"再試行の回数（1以上10以下。失敗後に追加で試す回数）","DelayMS":"再試行の前に待つ時間（ミリ秒、0以上60000以下）"}}
type Retry struct {
	Max     int `json:"max"`
	DelayMS int `json:"delay_ms,omitempty"`
}

// {"責務":{"validateRetry":"retry が mod ノードに付いていて、回数と待ち時間が範囲内かを確かめる"},
//
//	"処理":["mod ノードであることを確かめる","回数が1以上・上限以内であることを確かめる","待ち時間が0以上・上限以内であることを確かめる"],
//	"引数":{"n":"retry を持つノード"},"戻り値":{"err":"問題がなければnil"},"エラー":{"error":"種類・回数・待ち時間の誤り"}}
func validateRetry(n Node) error {
	if n.Type != TypeMod {
		return fmt.Errorf("ノード %q: retry は mod ノードだけに使えます", n.ID)
	}
	if n.Retry.Max < 1 || n.Retry.Max > maxRetryLimit {
		return fmt.Errorf("ノード %q: retry.max は1以上%d以下が必要です（%d）", n.ID, maxRetryLimit, n.Retry.Max)
	}
	if n.Retry.DelayMS < 0 || n.Retry.DelayMS > maxRetryDelayMS {
		return fmt.Errorf("ノード %q: retry.delay_ms は0以上%d以下が必要です（%d）", n.ID, maxRetryDelayMS, n.Retry.DelayMS)
	}
	return nil
}

// 失敗を受け取る出力ポートの名前。mod・loop・call ノードの失敗は、この項目から別のノードへ流せる。
const PortError = "error"

// {"責務":{"errorPortTypes":"error の出力を持てる種類（失敗しうるノード）の一覧"}}
var errorPortTypes = map[string]bool{TypeMod: true, TypeLoop: true, TypeCall: true}

// 論理演算ノードの入力の名前。and・or は a と b、not は a を使う。
var logicPorts = map[string][]string{TypeAnd: {"a", "b"}, TypeOr: {"a", "b"}, TypeNot: {"a"}}

// {"責務":{"hasPort":"入力の名前の一覧に、指定の名前が含まれるかを返す"},
//
//	"引数":{"ports":"入力の名前の一覧","port":"調べる名前"},"戻り値":{"ok":"含まれるか"}}
func hasPort(ports []string, port string) bool {
	for _, p := range ports {
		if p == port {
			return true
		}
	}
	return false
}
