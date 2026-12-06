// Package bench は、ベンチマークの定義（問題と採点）を読み、能力を呼んで採点し、結果を記録する。
// 設計: docs/benchmark-v1-draft.md
package bench

import (
	"context"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"CaseResult":"1問の結果を表す"},
//
//	"フィールド":{"ID":"問題のid","Passed":"合格か","Output":"モデルの答え（呼出しに成功した時）",
//	  "Reason":"採点の理由（短い説明）","Error":"呼出しや出力の読取りの失敗（無ければ空）"}}
type CaseResult struct {
	ID     string `json:"id"`
	Passed bool   `json:"passed"`
	Output string `json:"output,omitempty"`
	Reason string `json:"reason"`
	Error  string `json:"error,omitempty"`
	// 能力の呼出しの間にMODが送ったイベント（届いた順）と、上限を超えて捨てた件数
	Events        []event.Event `json:"events,omitempty"`
	EventsDropped int           `json:"events_dropped,omitempty"`
}

// 1問で保存するイベントの上限（件数）。
const maxCaseEvents = 200

// {"責務":{"Report":"1回のベンチマーク実行の結果を表す（results/benchmarks に記録する内容）"},
//
//	"フィールド":{"Suite":"定義のid","Capability":"呼んだ能力名","StartedAt・FinishedAt":"開始と終了（UTC）",
//	  "Total・Passed":"問題数と合格数","Cases":"問題ごとの結果"}}
type Report struct {
	Suite      string       `json:"suite"`
	Capability string       `json:"capability"`
	StartedAt  time.Time    `json:"started_at"`
	FinishedAt time.Time    `json:"finished_at"`
	Total      int          `json:"total"`
	Passed     int          `json:"passed"`
	Cases      []CaseResult `json:"cases"`
}

// {"責務":{"Run":"定義の全問題を能力で実行し、採点して結果を返す"},
//
//	"処理":["問題ごとに、定義の params と会話を入力にして能力を呼ぶ","出力の text を採点する",
//	  "呼出しに失敗しても、その問題を不合格として記録し、次の問題へ進む"],
//	"引数":{"ctx":"期限と取消し","inv":"呼出し口（Flowと同じ形）","s":"検査済みの定義","capability":"呼ぶ能力名（例 llm.chat）"},
//	"戻り値":{"r":"結果"},"副作用":"呼出先のMODが実際に動く（モデルへの要求など）"}
func Run(ctx context.Context, inv flow.Invoker, s Suite, capability string) Report {
	r := Report{Suite: s.ID, Capability: capability, StartedAt: time.Now().UTC(), Total: len(s.Cases)}
	for _, c := range s.Cases {
		// 期限切れ・取消しの後は、残りの問題を解かせず、不合格としても記録しない（結果が不完全になるため）。
		if ctx.Err() != nil {
			break
		}
		cr := runCase(ctx, inv, s, capability, c)
		if cr.Passed {
			r.Passed++
		}
		r.Cases = append(r.Cases, cr)
	}
	r.FinishedAt = time.Now().UTC()
	return r
}

// {"責務":{"runCase":"1問を実行して採点する"},
//
//	"処理":["入力を作る","能力を呼ぶ","出力の text を取り出す","採点する"],
//	"引数":{"ctx":"期限と取消し","inv":"呼出し口","s":"定義（params を使う）","capability":"能力名","c":"問題"},
//	"戻り値":{"cr":"問題の結果（失敗時は Error を入れる）"}}
//
// {"責務":{"runCase":"1問を解かせて採点し、その間にMODが送ったイベントを結果に載せる"},
//
//	"処理":["イベントの集め器を作り、文脈に載せる","問題を解く（runCaseWith）","集めたイベントを結果に写す"],
//	"引数":{"ctx":"文脈","inv":"呼出し口","s":"問題集","capability":"能力名","c":"問題"},
//	"戻り値":{"res":"1問の結果（イベントを含む）"}}
func runCase(ctx context.Context, inv flow.Invoker, s Suite, capability string, c Case) CaseResult {
	col := event.NewCollector(maxCaseEvents)
	res := runCaseWith(event.WithSink(ctx, col.Sink()), inv, s, capability, c)
	res.Events, res.EventsDropped = col.Snapshot()
	return res
}

// {"責務":{"runCaseWith":"1問を解かせて採点する（イベントの集めは runCase が行う）"},
//
//	"引数":{"ctx":"文脈（イベントの受け口を含む）","inv":"呼出し口","s":"問題集","capability":"能力名","c":"問題"},
//	"戻り値":{"res":"1問の結果"}}
func runCaseWith(ctx context.Context, inv flow.Invoker, s Suite, capability string, c Case) CaseResult {
	input, err := buildInput(s.Params, c.Messages)
	if err != nil {
		return CaseResult{ID: c.ID, Reason: "入力を作れませんでした", Error: err.Error()}
	}
	raw, err := inv.Invoke(ctx, protocol.Target{Capability: capability}, input)
	if err != nil {
		return CaseResult{ID: c.ID, Reason: "能力の呼出しに失敗しました", Error: err.Error()}
	}
	text, err := outputText(raw)
	if err != nil {
		return CaseResult{ID: c.ID, Reason: "出力を読めませんでした", Error: err.Error()}
	}
	ok, reason := Evaluate(c.Expect, text)
	return CaseResult{ID: c.ID, Passed: ok, Output: text, Reason: reason}
}

// {"責務":{"buildInput":"定義の params と会話を、能力の入力（JSONオブジェクト）にする"},
//
//	"処理":["params を複写する","会話を role と content の配列にして messages に入れる（会話が優先）"],
//	"引数":{"params":"全問題共通の生成パラメータ","msgs":"会話"},"戻り値":{"input":"入力のJSON"},
//	"エラー":{"error":"JSONにできない場合"}}
func buildInput(params map[string]any, msgs []Message) (json.RawMessage, error) {
	in := map[string]any{}
	for k, v := range params {
		in[k] = v
	}
	list := make([]map[string]any, 0, len(msgs))
	for _, m := range msgs {
		list = append(list, map[string]any{"role": m.Role, "content": m.Content})
	}
	in["messages"] = list
	return json.Marshal(in)
}

// {"責務":{"outputText":"能力の出力から text を取り出す"},
//
//	"引数":{"raw":"能力の出力（JSON）"},"戻り値":{"text":"モデルの答え"},
//	"エラー":{"error":"JSONでない、または text が無い場合"}}
func outputText(raw json.RawMessage) (string, error) {
	var out struct {
		Text *string `json:"text"`
	}
	if err := json.Unmarshal(raw, &out); err != nil {
		return "", fmt.Errorf("出力を読めません: %w", err)
	}
	if out.Text == nil {
		return "", fmt.Errorf("出力に text がありません")
	}
	return *out.Text, nil
}

// 結果の保存名に使えない文字を置き換える正規表現。
var unsafeName = regexp.MustCompile(`[^A-Za-z0-9._-]`)

// {"責務":{"WriteReport":"結果を dir の下に JSON で新しく保存する（既存のファイルは上書きしない）"},
//
//	"処理":["dirを作る","定義のidと開始時刻からファイル名を作る（記号は _ に置き換える）",
//	  "排他的に新規作成して整形したJSONを書く"],
//	"引数":{"dir":"保存先（例 results/benchmarks）","r":"結果"},"戻り値":{"path":"保存したファイルの場所"},
//	"副作用":"ファイルを1つ作る","エラー":{"error":"作れない、または同名が既にある場合"}}
func WriteReport(dir string, r Report) (string, error) {
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return "", err
	}
	name := fmt.Sprintf("%s-%s.json", unsafeName.ReplaceAllString(r.Suite, "_"), r.StartedAt.Format("20060102-150405.000"))
	path := filepath.Join(dir, name)
	data, err := json.MarshalIndent(r, "", "  ")
	if err != nil {
		return "", err
	}
	data = append(data, '\n')
	f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
	if err != nil {
		return "", err
	}
	if _, err := f.Write(data); err != nil {
		f.Close()
		return "", err
	}
	if err := f.Close(); err != nil {
		return "", err
	}
	return path, nil
}
