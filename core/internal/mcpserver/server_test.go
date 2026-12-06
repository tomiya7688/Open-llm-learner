package mcpserver

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/project"
)

// 要求の行を流し、応答を1行ずつ読み直して返す。
func session(t *testing.T, lines ...string) []map[string]any {
	t.Helper()
	var out bytes.Buffer
	if err := Serve(strings.NewReader(strings.Join(lines, "\n")+"\n"), &out); err != nil {
		t.Fatalf("Serve: %v", err)
	}
	var res []map[string]any
	for _, ln := range strings.Split(strings.TrimSpace(out.String()), "\n") {
		if ln == "" {
			continue
		}
		var m map[string]any
		if err := json.Unmarshal([]byte(ln), &m); err != nil {
			t.Fatalf("応答が JSON ではありません: %q", ln)
		}
		res = append(res, m)
	}
	return res
}

// 応答の本文（content[0].text）を取り出す。
func textOf(t *testing.T, m map[string]any) string {
	t.Helper()
	result, _ := m["result"].(map[string]any)
	content, _ := result["content"].([]any)
	if len(content) == 0 {
		t.Fatalf("本文がありません: %v", m)
	}
	return content[0].(map[string]any)["text"].(string)
}

// {"責務":{"TestInitializeAndToolList":"初期化と tools/list が応答し、通知には応答しないことを確かめる"},
//
//	"処理":["initialized の通知を挟んで要求を流す","応答が要求の数だけで、ツールの名前が揃っていることを見る"]}
func TestInitializeAndToolList(t *testing.T) {
	res := session(t,
		`{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}`,
		`{"jsonrpc":"2.0","method":"notifications/initialized"}`,
		`{"jsonrpc":"2.0","id":2,"method":"tools/list"}`)
	if len(res) != 2 {
		t.Fatalf("応答は2件のはずが %d 件: %v", len(res), res)
	}
	info := res[0]["result"].(map[string]any)["serverInfo"].(map[string]any)
	if info["name"] != "open-llm-learner" {
		t.Fatalf("serverInfo = %v", info)
	}
	var names []string
	for _, x := range res[1]["result"].(map[string]any)["tools"].([]any) {
		names = append(names, x.(map[string]any)["name"].(string))
	}
	if strings.Join(names, ",") != "oll_bench,oll_bench_compare,oll_check,oll_run,oll_runs,oll_task,oll_task_history,oll_task_list,oll_task_plan" {
		t.Fatalf("tools = %v", names)
	}
}

// {"責務":{"TestRunAndCheckThroughTools":"oll_run と oll_check が Project を実行・検査し、結果を本文で返すことを確かめる"},
//
//	"処理":["入力を返すだけの入口を持つProjectを作る","oll_check で OK、oll_run で入力が返ることを見る"]}
func TestRunAndCheckThroughTools(t *testing.T) {
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(p.Dir, "flows"), 0o755); err != nil {
		t.Fatal(err)
	}
	flow := `{"format":"open-llm-learner.flow","format_version":"1","nodes":[{"id":"s","type":"start"},{"id":"e","type":"end"}],"edges":[{"from":"s.text","to":"e.text"}]}`
	if err := os.WriteFile(filepath.Join(p.Dir, "flows", "main.flow.json"), []byte(flow), 0o644); err != nil {
		t.Fatal(err)
	}
	p.Entrypoints = map[string]string{"default": "flows/main.flow.json"}
	if err := p.Save(); err != nil {
		t.Fatal(err)
	}
	dir, _ := json.Marshal(p.Dir)
	res := session(t,
		`{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"oll_check","arguments":{"project":`+string(dir)+`}}}`,
		`{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"oll_run","arguments":{"project":`+string(dir)+`,"input":{"text":"abc"}}}}`)
	if got := textOf(t, res[0]); !strings.Contains(got, "default: OK") {
		t.Fatalf("oll_check の本文 = %q", got)
	}
	if got := textOf(t, res[1]); !strings.Contains(got, `"text": "abc"`) {
		t.Fatalf("oll_run の本文 = %q", got)
	}
	if res[1]["result"].(map[string]any)["isError"] != false {
		t.Fatalf("成功なのに isError: %v", res[1])
	}
}

// {"責務":{"TestToolFailureAndProtocolErrors":"ツールの失敗は isError で返し、未知のツールや壊れた行は JSON-RPC の誤りで返すことを確かめる"},
//
//	"処理":["存在しないProjectの oll_run を呼ぶ","未知のツールと壊れた行を流す","それぞれの種類の応答を見る"]}
func TestToolFailureAndProtocolErrors(t *testing.T) {
	res := session(t,
		`{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"oll_run","arguments":{"project":"/no/such/project"}}}`,
		`{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"nope"}}`,
		`{"jsonrpc":"2.0","id":3,"method":"no/such"}`,
		`{"broken`)
	if res[0]["result"].(map[string]any)["isError"] != true {
		t.Fatalf("失敗が isError になっていません: %v", res[0])
	}
	if e := res[1]["error"].(map[string]any); e["code"] != float64(-32602) {
		t.Fatalf("未知のツールの誤り = %v", e)
	}
	if e := res[2]["error"].(map[string]any); e["code"] != float64(-32601) {
		t.Fatalf("未知のメソッドの誤り = %v", e)
	}
	if e := res[3]["error"].(map[string]any); e["code"] != float64(-32700) {
		t.Fatalf("壊れた行の誤り = %v", e)
	}
}

// {"責務":{"TestRunsToolListsAndShowsOneRecord":"oll_runs が実行記録の一覧と、識別子での1件の表示を返すことを確かめる"},
//
//	"処理":["実行記録を1件保存したProjectを作る","一覧に識別子が出ること、識別子を指定すると状態がJSONに出ることを見る"]}
func TestRunsToolListsAndShowsOneRecord(t *testing.T) {
	p, err := project.Create(filepath.Join(t.TempDir(), "proj"), "demo", "")
	if err != nil {
		t.Fatal(err)
	}
	if _, err := project.SaveRun(p, project.RunRecord{ID: "run-x", Entry: "default", Status: "succeeded"}); err != nil {
		t.Fatal(err)
	}
	dir, _ := json.Marshal(p.Dir)
	res := session(t,
		`{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"oll_runs","arguments":{"project":`+string(dir)+`}}}`,
		`{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"oll_runs","arguments":{"project":`+string(dir)+`,"id":"run-x"}}}`)
	if got := textOf(t, res[0]); !strings.Contains(got, "run-x") || !strings.Contains(got, "succeeded") {
		t.Fatalf("一覧 = %q", got)
	}
	if got := textOf(t, res[1]); !strings.Contains(got, `"status": "succeeded"`) {
		t.Fatalf("1件 = %q", got)
	}
}
