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
	// judge で採点した時の、判定用モデルの出力（判定の根拠を後から確かめるため）
	Judge string `json:"judge,omitempty"`
	// 能力の呼出しの間にMODが送ったイベント（届いた順）と、上限を超えて捨てた件数
	Events        []event.Event `json:"events,omitempty"`
	EventsDropped int           `json:"events_dropped,omitempty"`
}

// 1問で保存するイベントの上限（件数）。
const maxCaseEvents = 200

// {"責務":{"Report":"1回のベンチマーク実行の結果を表す（results/benchmarks に記録する内容）"},
//
//	"フィールド":{"Suite":"定義のid","Capability":"呼んだ能力名","StartedAt・FinishedAt":"開始と終了（UTC）",
//	  "Total・Passed":"問題数と合格数","Mod":"答えを出したMODの id","JudgeMod":"判定に使ったMODの id（judge を使った時だけ）",
//	  "ModVersion・ModDigest":"答えを出したMODの版と要約","JudgeDigest":"判定に使ったMODの要約",
//	  "Cases":"問題ごとの結果"}}
type Report struct {
	Suite      string    `json:"suite"`
	Capability string    `json:"capability"`
	StartedAt  time.Time `json:"started_at"`
	FinishedAt time.Time `json:"finished_at"`
	Total      int       `json:"total"`
	Passed     int       `json:"passed"`
	// 答えを出したMOD（能力 capability を束縛したMOD）と、判定に使ったMOD（judge を使った時だけ）
	Mod      string `json:"mod,omitempty"`
	JudgeMod string `json:"judge_mod,omitempty"`
	// そのMODの版と要約（project.json の記録）。同じ id でも中身が変わったことを見分けるために残す
	ModVersion  string       `json:"mod_version,omitempty"`
	ModDigest   string       `json:"mod_digest,omitempty"`
	JudgeDigest string       `json:"judge_digest,omitempty"`
	Cases       []CaseResult `json:"cases"`
}

// {"責務":{"CheckResume":"途中で止まった結果が、この定義と能力の続きとして使えるかを確かめる"},
//
//	"処理":["問題集の id と能力名が一致するかを見る","途中結果の問題が定義の中にあるかを見る"],
//	"引数":{"s":"定義","capability":"能力名","prior":"途中で止まった結果"},
//	"エラー":{"error":"別の定義・能力の結果、または定義に無い問題を含む場合"}}
func CheckResume(s Suite, capability string, prior Report) error {
	if prior.Suite != s.ID {
		return fmt.Errorf("途中結果の問題集 %q が、指定の定義 %q と違います", prior.Suite, s.ID)
	}
	if prior.Capability != capability {
		return fmt.Errorf("途中結果の能力 %q が、指定の能力 %q と違います", prior.Capability, capability)
	}
	ids := map[string]bool{}
	for _, c := range s.Cases {
		ids[c.ID] = true
	}
	for _, c := range prior.Cases {
		if !ids[c.ID] {
			return fmt.Errorf("途中結果の問題 %q は、定義にありません", c.ID)
		}
	}
	return nil
}

// {"責務":{"Run":"定義の全問題を能力で実行し、採点して結果を返す"},
//
//	"処理":["問題ごとに、定義の params と会話を入力にして能力を呼ぶ","出力の text を採点する",
//	  "呼出しに失敗しても、その問題を不合格として記録し、次の問題へ進む"],
//	"引数":{"ctx":"期限と取消し","inv":"呼出し口（Flowと同じ形）","s":"検査済みの定義","capability":"呼ぶ能力名（例 llm.chat）"},
//	"戻り値":{"r":"結果"},"副作用":"呼出先のMODが実際に動く（モデルへの要求など）"}
func Run(ctx context.Context, inv flow.Invoker, s Suite, capability string) Report {
	return RunWith(ctx, inv, s, capability, "", nil)
}

// {"責務":{"RunWith":"定義の問題を能力で解かせる。途中で止まった結果（prior）があれば、解いた問題を引き継ぎ、残りだけを解く"},
//
//	"処理":["prior が無ければ、全問題を解く","prior があれば、その問題の結果と開始時刻を引き継ぎ、残りだけを解く",
//	  "期限切れ・取消しの時は、そこで止まり、それまでの問題の結果だけを返す（Cases の数で完了を判定できる）"],
//	"引数":{"ctx":"期限と取消し","inv":"呼出し口","s":"検査済みの定義","capability":"能力名","prior":"途中で止まった結果（無ければ nil）"},
//	"戻り値":{"r":"結果（期限切れで止まった時は Cases が Total より少ない）"},
//	"副作用":"prior の問題は解き直さない（呼出し先のMODは残りの問題だけを受ける）"}
func RunWith(ctx context.Context, inv flow.Invoker, s Suite, capability, judge string, prior *Report) Report {
	r := Report{Suite: s.ID, Capability: capability, StartedAt: time.Now().UTC(), Total: len(s.Cases)}
	done := map[string]bool{}
	if prior != nil {
		r.StartedAt = prior.StartedAt
		for _, c := range prior.Cases {
			done[c.ID] = true
			if c.Passed {
				r.Passed++
			}
			r.Cases = append(r.Cases, c)
		}
	}
	for _, c := range s.Cases {
		if done[c.ID] {
			continue
		}
		// 期限切れ・取消しの後は、残りの問題を解かせず、不合格としても記録しない（結果が不完全になるため）。
		if ctx.Err() != nil {
			break
		}
		cr := runCase(ctx, inv, s, capability, judge, c)
		// 呼出しの途中で期限が切れた問題は、答えが無いので結果に入れない（不合格として残すと、再開時に解き直されず誤った結果になる）。
		if ctx.Err() != nil {
			break
		}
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
//	"引数":{"ctx":"文脈","inv":"呼出し口","s":"問題集","capability":"能力名","judge":"判定の能力名（judge の問題がある時だけ使う）","c":"問題"},
//	"戻り値":{"res":"1問の結果（イベントを含む）"}}
func runCase(ctx context.Context, inv flow.Invoker, s Suite, capability, judge string, c Case) CaseResult {
	col := event.NewCollector(maxCaseEvents)
	res := runCaseWith(event.WithSink(ctx, col.Sink()), inv, s, capability, judge, c)
	res.Events, res.EventsDropped = col.Snapshot()
	return res
}

// {"責務":{"runCaseWith":"1問を解かせて採点する（イベントの集めは runCase が行う）"},
//
//	"引数":{"ctx":"文脈（イベントの受け口を含む）","inv":"呼出し口","s":"問題集","capability":"能力名","judge":"判定の能力名","c":"問題"},
//	"戻り値":{"res":"1問の結果"}}
func runCaseWith(ctx context.Context, inv flow.Invoker, s Suite, capability, judge string, c Case) CaseResult {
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
	if c.Expect.Type == ExpectJudge {
		return runJudge(ctx, inv, s, judge, c, text)
	}
	ok, reason := Evaluate(c.Expect, text)
	return CaseResult{ID: c.ID, Passed: ok, Output: text, Reason: reason}
}

// {"責務":{"runJudge":"判定用のモデルに、答えが基準を満たすかを判定させる"},
//
//	"処理":["判定の能力が無ければ、不合格として記録する","依頼文（問題・答え・基準）を作り、判定の能力を呼ぶ","出力から合格・不合格を読む（読めなければ不合格）"],
//	"引数":{"ctx":"文脈","inv":"呼出し口","s":"問題集（params を判定にも使う）","judge":"判定の能力名","c":"問題","text":"採点される答え"},
//	"戻り値":{"cr":"問題の結果（判定の出力を Judge に入れる）"},
//	"エラー":{"error":"判定の呼出しに失敗した時は、Error を入れて不合格にする"}}
func runJudge(ctx context.Context, inv flow.Invoker, s Suite, judge string, c Case, text string) CaseResult {
	if judge == "" {
		return CaseResult{ID: c.ID, Reason: "判定の能力が指定されていません", Output: text}
	}
	prompt := JudgePrompt(questionText(c.Messages), text, c.Expect.Value)
	input, err := buildInput(s.Params, []Message{{Role: "user", Content: prompt}})
	if err != nil {
		return CaseResult{ID: c.ID, Reason: "判定の入力を作れませんでした", Error: err.Error(), Output: text}
	}
	raw, err := inv.Invoke(ctx, protocol.Target{Capability: judge}, input)
	if err != nil {
		return CaseResult{ID: c.ID, Reason: "判定の能力の呼出しに失敗しました", Error: err.Error(), Output: text}
	}
	verdict, err := outputText(raw)
	if err != nil {
		return CaseResult{ID: c.ID, Reason: "判定の出力を読めませんでした", Error: err.Error(), Output: text}
	}
	passed, _, reason := ParseJudgeVerdict(verdict)
	return CaseResult{ID: c.ID, Passed: passed, Output: text, Reason: reason, Judge: verdict}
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
	return writeNamed(dir, r, r.StartedAt)
}

// {"責務":{"WritePartial":"途中で止まった結果を、この回の終わりの時刻を名前にして dir に新しく保存する（再開の回ごとに名前が重ならない）"},
//
//	"処理":["名前に問題集のidと、この回の終了時刻を使う","WriteReport と同じく排他的に新規作成する"],
//	"引数":{"dir":"保存先（例 results/benchmarks/partial）","r":"途中結果"},"戻り値":{"path":"保存したファイルの場所"},
//	"副作用":"ファイルを1つ作る","エラー":{"error":"作れない、または同名が既にある場合"}}
func WritePartial(dir string, r Report) (string, error) {
	return writeNamed(dir, r, r.FinishedAt)
}

// {"責務":{"writeNamed":"結果を、指定の時刻を名前に使って dir に JSON で新しく保存する（既存のファイルは上書きしない）"},
//
//	"処理":["dirを作る","問題集のidと時刻からファイル名を作る（記号は _ に置き換える）","排他的に新規作成して整形したJSONを書く"],
//	"引数":{"dir":"保存先","r":"結果","stamp":"ファイル名に使う時刻"},"戻り値":{"path":"保存したファイルの場所"},
//	"副作用":"ファイルを1つ作る","エラー":{"error":"作れない、または同名が既にある場合"}}
func writeNamed(dir string, r Report, stamp time.Time) (string, error) {
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return "", err
	}
	name := fmt.Sprintf("%s-%s.json", unsafeName.ReplaceAllString(r.Suite, "_"), stamp.Format("20060102-150405.000"))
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
