package bench

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 試験で使う定義（2問。1問目は contains、2問目は equals）。
const sampleSuite = `{"format":"open-llm-learner.benchmark","format_version":"1","id":"arith",
"params":{"temperature":0,"max_tokens":2048},
"cases":[
 {"id":"add","messages":[{"role":"user","content":"1+1は？"}],"expect":{"type":"contains","value":"2"}},
 {"id":"mul","messages":[{"role":"user","content":"2*3は？"}],"expect":{"type":"equals","value":"6"}}
]}`

// 呼出しを記録し、答えを関数で決める試験用の呼出し口。
type fakeInvoker struct {
	gotCap string
	answer func(in map[string]any) (string, error)
}

// {"責務":{"Invoke":"試験用に、入力に応じた答えを text として返す"},
//
//	"引数":{"ctx":"未使用","t":"呼出先（能力名を記録する）","input":"入力"},"戻り値":{"output":"{text}のJSON"}}
func (f *fakeInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	f.gotCap = t.Capability
	var in map[string]any
	if err := json.Unmarshal(input, &in); err != nil {
		return nil, err
	}
	text, err := f.answer(in)
	if err != nil {
		return nil, err
	}
	return json.Marshal(map[string]any{"text": text})
}

// {"責務":{"lastUser":"試験用に、入力の messages から最後の user の内容を取り出す"},
//
//	"引数":{"in":"入力"},"戻り値":{"content":"内容（無ければ空）"}}
func lastUser(in map[string]any) string {
	msgs, _ := in["messages"].([]any)
	content := ""
	for _, m := range msgs {
		mm, _ := m.(map[string]any)
		if mm["role"] == "user" {
			content, _ = mm["content"].(string)
		}
	}
	return content
}

func TestParseSampleSuite(t *testing.T) {
	s, err := Parse([]byte(sampleSuite))
	if err != nil {
		t.Fatalf("Parse: %v", err)
	}
	if len(s.Cases) != 2 || s.ID != "arith" {
		t.Fatalf("unexpected suite: %+v", s)
	}
}

func TestValidateRejects(t *testing.T) {
	base := func() Suite {
		s, _ := Parse([]byte(sampleSuite))
		return s
	}
	cases := map[string]func(s *Suite){
		"format":      func(s *Suite) { s.Format = "other" },
		"version":     func(s *Suite) { s.FormatVersion = "2" },
		"no id":       func(s *Suite) { s.ID = "" },
		"no cases":    func(s *Suite) { s.Cases = nil },
		"empty case":  func(s *Suite) { s.Cases[0].ID = "" },
		"dup case":    func(s *Suite) { s.Cases[1].ID = s.Cases[0].ID },
		"no messages": func(s *Suite) { s.Cases[0].Messages = nil },
		"bad type":    func(s *Suite) { s.Cases[0].Expect.Type = "fuzzy" },
		"bad regex":   func(s *Suite) { s.Cases[0].Expect = Expect{Type: ExpectRegex, Value: "("} },
		"no value":    func(s *Suite) { s.Cases[0].Expect.Value = "" },
	}
	for name, mutate := range cases {
		s := base()
		mutate(&s)
		if err := s.Validate(); err == nil {
			t.Errorf("%s: Validate accepted an invalid suite", name)
		}
	}
}

func TestParseRejectsBrokenJSON(t *testing.T) {
	if _, err := Parse([]byte("{")); err == nil {
		t.Fatal("broken JSON was accepted")
	}
}

func TestEvaluate(t *testing.T) {
	cases := []struct {
		e      Expect
		output string
		want   bool
	}{
		{Expect{ExpectContains, "2"}, "答えは2です", true},
		{Expect{ExpectContains, "3"}, "答えは2です", false},
		{Expect{ExpectEquals, "6"}, "  6\n", true},
		{Expect{ExpectEquals, "6"}, "6.", false},
		{Expect{ExpectRegex, `^\d+$`}, "42", true},
		{Expect{ExpectRegex, `^\d+$`}, "42年", false},
		{Expect{"unknown", "x"}, "x", false},
	}
	for _, c := range cases {
		got, reason := Evaluate(c.e, c.output)
		if got != c.want || reason == "" {
			t.Errorf("Evaluate(%+v, %q) = %v (%q), want %v", c.e, c.output, got, reason, c.want)
		}
	}
}

func TestRunScoresCasesAndPassesParams(t *testing.T) {
	s, _ := Parse([]byte(sampleSuite))
	maxTokens := 0.0
	inv := &fakeInvoker{answer: func(in map[string]any) (string, error) {
		maxTokens, _ = in["max_tokens"].(float64)
		switch lastUser(in) {
		case "1+1は？":
			return "答えは2です", nil
		default:
			return "5", nil
		}
	}}
	r := Run(context.Background(), inv, s, "llm.chat")
	if inv.gotCap != "llm.chat" {
		t.Errorf("capability = %q, want llm.chat", inv.gotCap)
	}
	if maxTokens != 2048 {
		t.Errorf("params were not passed: max_tokens = %v", maxTokens)
	}
	if r.Total != 2 || r.Passed != 1 || len(r.Cases) != 2 {
		t.Fatalf("report = total %d passed %d cases %d, want 2/1/2", r.Total, r.Passed, len(r.Cases))
	}
	if !r.Cases[0].Passed || r.Cases[1].Passed || r.Cases[1].Output != "5" {
		t.Errorf("case results = %+v", r.Cases)
	}
	if r.Suite != "arith" || r.Capability != "llm.chat" || r.FinishedAt.Before(r.StartedAt) {
		t.Errorf("report header = %+v", r)
	}
}

func TestRunRecordsInvokeErrorAndContinues(t *testing.T) {
	s, _ := Parse([]byte(sampleSuite))
	inv := &fakeInvoker{answer: func(in map[string]any) (string, error) {
		if lastUser(in) == "1+1は？" {
			return "", errors.New("UPSTREAM_UNAVAILABLE")
		}
		return "6", nil
	}}
	r := Run(context.Background(), inv, s, "llm.chat")
	if r.Passed != 1 || r.Cases[0].Passed || r.Cases[0].Error == "" {
		t.Fatalf("error case not recorded as failed: %+v", r.Cases)
	}
	if !r.Cases[1].Passed {
		t.Fatalf("the next case did not run: %+v", r.Cases[1])
	}
}

func TestWriteReportCreatesFileAndRefusesOverwrite(t *testing.T) {
	s, _ := Parse([]byte(sampleSuite))
	r := Run(context.Background(), &fakeInvoker{answer: func(map[string]any) (string, error) { return "2 6", nil }}, s, "llm.chat")
	dir := filepath.Join(t.TempDir(), "results", "benchmarks")
	path, err := WriteReport(dir, r)
	if err != nil {
		t.Fatalf("WriteReport: %v", err)
	}
	if !strings.HasPrefix(filepath.Base(path), "arith-") {
		t.Errorf("file name = %q", filepath.Base(path))
	}
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	var back Report
	if err := json.Unmarshal(data, &back); err != nil || back.Passed != 1 {
		t.Fatalf("saved report = %+v (%v)", back, err)
	}
	if _, err := WriteReport(dir, r); err == nil {
		t.Error("second write with the same name was not refused")
	}
}

// 呼出しの文脈へ、固定の件数のイベントを送る呼出し口（問題ごとのイベントの試験用）。
type eventingInvoker struct{ n int }

// {"責務":{"Invoke":"文脈の受け口へ2件のイベントを送り、固定の答えを返す"},
//
//	"処理":["受け口があれば、status を n 件送る","text を持つ結果を返す"],
//	"引数":{"ctx":"文脈","t":"呼出先","input":"入力"},"戻り値":{"output":"{text}"}}
func (e eventingInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	if sink := event.From(ctx); sink != nil {
		for i := 0; i < e.n; i++ {
			sink(event.Event{Name: "status", Data: json.RawMessage(`{"phase":"request"}`)})
		}
	}
	return json.RawMessage(`{"text":"2"}`), nil
}

// {"責務":{"TestRunRecordsEventsPerCase":"問題ごとに、呼出しの間のMODのイベントが結果に載ることを確かめる"},
//
//	"処理":["2件のイベントを送る呼出し口で問題集を解く","各問題に2件ずつ載り、捨てた件数が0であることを見る"]}
func TestRunRecordsEventsPerCase(t *testing.T) {
	s, err := Parse([]byte(sampleSuite))
	if err != nil {
		t.Fatal(err)
	}
	rep := Run(context.Background(), eventingInvoker{n: 2}, s, "llm.chat")
	for _, c := range rep.Cases {
		if len(c.Events) != 2 || c.Events[0].Name != "status" || c.EventsDropped != 0 {
			t.Fatalf("問題 %s のイベント = %+v（捨て %d）", c.ID, c.Events, c.EventsDropped)
		}
	}
}

// {"責務":{"TestRunStopsWhenContextEnds":"期限切れの後は問題を解かず、不合格の記録も作らないことを確かめる"},
//
//	"引数":{"t":"テストの状態"},
//	"補足":"呼出し口を使う前に止まるので、nil のままでよい"}
func TestRunStopsWhenContextEnds(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	s := Suite{ID: "s", Cases: []Case{{ID: "a"}, {ID: "b"}}}
	r := Run(ctx, nil, s, "llm.chat")
	if r.Total != 2 || len(r.Cases) != 0 {
		t.Fatalf("期限切れ後に問題を記録しています: total=%d cases=%d", r.Total, len(r.Cases))
	}
}

// {"責務":{"TestEvaluateNotContains":"not_contains は、基準の語句を含まない答えを合格にし、含む答えを不合格にすることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestEvaluateNotContains(t *testing.T) {
	e := Expect{Type: ExpectNotContains, Value: "禁止"}
	if ok, _ := Evaluate(e, "問題ありません"); !ok {
		t.Fatal("含まない答えを不合格にしています")
	}
	if ok, _ := Evaluate(e, "これは禁止です"); ok {
		t.Fatal("含む答えを合格にしています")
	}
}

// {"責務":{"TestRunWithResumesOnlyRemainingCases":"途中結果の問題は解き直さず、残りの問題だけを解いて結果を完成させることを確かめる"},
//
//	"引数":{"t":"テストの状態"},
//	"補足":"開始時刻は途中結果のものを引き継ぐ"}
func TestRunWithResumesOnlyRemainingCases(t *testing.T) {
	s := Suite{ID: "s", Cases: []Case{
		{ID: "a", Messages: []Message{{Role: "user", Content: "a"}}, Expect: Expect{Type: ExpectContains, Value: "a"}},
		{ID: "b", Messages: []Message{{Role: "user", Content: "b"}}, Expect: Expect{Type: ExpectContains, Value: "b"}},
	}}
	started := time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC)
	prior := Report{Suite: "s", Capability: "llm.chat", StartedAt: started, Total: 2, Passed: 1,
		Cases: []CaseResult{{ID: "a", Passed: true, Output: "a"}}}
	asked := []string{}
	inv := &fakeInvoker{answer: func(in map[string]any) (string, error) {
		asked = append(asked, lastUser(in))
		return "b", nil
	}}
	r := RunWith(context.Background(), inv, s, "llm.chat", "", &prior)
	if len(asked) != 1 || asked[0] != "b" {
		t.Fatalf("解き直した問題があります: %v", asked)
	}
	if r.Passed != 2 || len(r.Cases) != 2 || !r.StartedAt.Equal(started) {
		t.Fatalf("結果が完成していません: %+v", r)
	}
}

// {"責務":{"TestCheckResumeRejectsOtherSuite":"別の問題集・別の能力・定義に無い問題の途中結果を、続きとして拒否することを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestCheckResumeRejectsOtherSuite(t *testing.T) {
	s := Suite{ID: "s", Cases: []Case{{ID: "a"}}}
	if err := CheckResume(s, "llm.chat", Report{Suite: "other", Capability: "llm.chat"}); err == nil {
		t.Fatal("別の問題集を拒否していません")
	}
	if err := CheckResume(s, "llm.chat", Report{Suite: "s", Capability: "x"}); err == nil {
		t.Fatal("別の能力を拒否していません")
	}
	if err := CheckResume(s, "llm.chat", Report{Suite: "s", Capability: "llm.chat", Cases: []CaseResult{{ID: "zz"}}}); err == nil {
		t.Fatal("定義に無い問題を拒否していません")
	}
	if err := CheckResume(s, "llm.chat", Report{Suite: "s", Capability: "llm.chat", Cases: []CaseResult{{ID: "a"}}}); err != nil {
		t.Fatalf("正しい途中結果を拒否しています: %v", err)
	}
}

// {"責務":{"TestParseJudgeVerdict":"判定用モデルの出力を、合格・不合格・読めない（印が無い・不明な語）に分けることを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestParseJudgeVerdict(t *testing.T) {
	cases := []struct {
		text             string
		wantPass, wantOK bool
	}{
		{"判定: 合格", true, true},
		{"判定: 不合格", false, true},
		{"  判定: 合格  \n理由: 基準を満たす", true, true},
		{"説明だけで印がありません", false, false},
		{"判定: たぶん", false, false},
		{"判定: 合格とは言えません", false, false},
		{"判定: 合格。", true, true},
	}
	for _, c := range cases {
		passed, ok, _ := ParseJudgeVerdict(c.text)
		if passed != c.wantPass || ok != c.wantOK {
			t.Fatalf("%q: passed=%v ok=%v", c.text, passed, ok)
		}
	}
}

// {"責務":{"TestRunJudgesAnswerWithJudgeCapability":"judge の問題は、判定の能力を呼んで合否を決め、判定の出力を結果に残すことを確かめる"},
//
//	"引数":{"t":"テストの状態"},
//	"補足":"判定の依頼文には基準が入るので、それを目印にして判定の呼出しを見分ける"}
func TestRunJudgesAnswerWithJudgeCapability(t *testing.T) {
	s := Suite{ID: "s", Cases: []Case{
		{ID: "j", Messages: []Message{{Role: "user", Content: "問い"}}, Expect: Expect{Type: ExpectJudge, Value: "丁寧である"}},
	}}
	var judgeCaps []string
	inv := &fakeInvoker{answer: func(in map[string]any) (string, error) {
		if strings.Contains(lastUser(in), "採点の基準") {
			return "判定: 合格", nil
		}
		return "はい、どうぞ", nil
	}}
	r := RunWith(context.Background(), inv, s, "llm.chat", "llm.judge", nil)
	judgeCaps = append(judgeCaps, inv.gotCap)
	if r.Passed != 1 || r.Cases[0].Judge != "判定: 合格" || r.Cases[0].Output != "はい、どうぞ" {
		t.Fatalf("判定の結果が違います: %+v", r.Cases[0])
	}
	if len(judgeCaps) != 1 || judgeCaps[0] != "llm.judge" {
		t.Fatalf("判定の能力が使われていません: %v", judgeCaps)
	}
}

// {"責務":{"TestRunJudgeWithoutCapabilityFails":"判定の能力が無い時は、judge の問題を不合格にして理由を残すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestRunJudgeWithoutCapabilityFails(t *testing.T) {
	s := Suite{ID: "s", Cases: []Case{
		{ID: "j", Messages: []Message{{Role: "user", Content: "問い"}}, Expect: Expect{Type: ExpectJudge, Value: "丁寧"}},
	}}
	inv := &fakeInvoker{answer: func(in map[string]any) (string, error) { return "答え", nil }}
	r := RunWith(context.Background(), inv, s, "llm.chat", "", nil)
	if r.Passed != 0 || r.Cases[0].Reason == "" {
		t.Fatalf("判定の能力が無いのに合格にしています: %+v", r.Cases[0])
	}
}
