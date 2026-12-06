// Package mcpserver は、エディタ（VS Code の Copilot の Agent 機能など）から使える MCP サーバーを、stdio で提供する。
// 公開するのは Project の実行・ベンチマーク・検査。権限の扱いは oll run・oll bench と同じ。
// 設計: docs/editor-integration-v1-draft.md
package mcpserver

import (
	"bufio"
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"sort"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/cli"
)

// 対応するMCPの版と、サーバーの版。
const (
	protocolVersion = "2024-11-05"
	serverVersion   = "0.1.0"
)

// {"責務":{"request":"クライアントからのJSON-RPCの要求を表す"},
//
//	"フィールド":{"ID":"要求の番号（無い時は通知で、応答しない）","Method":"メソッド名","Params":"引数のJSON"}}
type request struct {
	JSONRPC string          `json:"jsonrpc"`
	ID      json.RawMessage `json:"id,omitempty"`
	Method  string          `json:"method"`
	Params  json.RawMessage `json:"params,omitempty"`
}

// {"責務":{"response":"サーバーからのJSON-RPCの応答を表す（結果か誤りの一方）"},
//
//	"フィールド":{"ID":"要求の番号","Result":"結果","Error":"JSON-RPCの誤り"}}
type response struct {
	JSONRPC string          `json:"jsonrpc"`
	ID      json.RawMessage `json:"id"`
	Result  any             `json:"result,omitempty"`
	Error   *rpcError       `json:"error,omitempty"`
}

// {"責務":{"rpcError":"JSON-RPCの誤りを表す"},"フィールド":{"Code":"誤りの番号","Message":"説明"}}
type rpcError struct {
	Code    int    `json:"code"`
	Message string `json:"message"`
}

// {"責務":{"toolResult":"ツールの結果（MCPの形式）を表す"},"フィールド":{"Content":"本文の一覧","IsError":"ツールの失敗か"}}
type toolResult struct {
	Content []textContent `json:"content"`
	IsError bool          `json:"isError"`
}

// {"責務":{"textContent":"本文の1件（テキスト）を表す"},"フィールド":{"Type":"常に text","Text":"本文"}}
type textContent struct {
	Type string `json:"type"`
	Text string `json:"text"`
}

// {"責務":{"tool":"公開するツール1つ（説明・入力の形・実行）を表す"},
//
//	"フィールド":{"description":"説明","schema":"入力の形（JSON Schema）","run":"引数を受けて結果の本文を返す"}}
type tool struct {
	description string
	schema      map[string]any
	run         func(args map[string]any) (string, error)
}

// 公開するツールの一覧。名前はエディタの表示にそのまま出る。
var tools = map[string]tool{
	"oll_run": {
		description: "Projectの入口のFlowを実行し、結果（JSON）を返す。MODは project.json の権限に従って動く。",
		schema: objectSchema(map[string]any{
			"project": stringProp("Projectのフォルダ"),
			"entry":   stringProp("入口の名前（既定 default）"),
			"input":   map[string]any{"type": "object", "description": "入力（JSONのオブジェクト）"},
		}, "project"),
		run: runFlow,
	},
	"oll_bench": {
		description: "ベンチマーク定義を能力（既定 llm.chat）で解かせて採点し、結果を results/benchmarks に保存する。",
		schema: objectSchema(map[string]any{
			"project":    stringProp("Projectのフォルダ"),
			"suite":      stringProp("ベンチマーク定義のファイル（Projectの外でも可）"),
			"capability": stringProp("問題を解かせる能力名（既定 llm.chat）"),
		}, "project", "suite"),
		run: runBench,
	},
	"oll_runs": {
		description: "Projectの実行記録を一覧する。識別子を指定すると、その1件（ノードごとの状態・時刻・エラー・イベントを含む）をJSONで返す。",
		schema: objectSchema(map[string]any{
			"project": stringProp("Projectのフォルダ"),
			"id":      stringProp("実行の識別子（省くと一覧。一覧では task・stage で絞れる）"),
			"task":    stringProp("タスクの識別子で絞る（一覧の時だけ）"),
			"stage":   stringProp("段階の名前で絞る（一覧の時だけ）"),
			"limit":   map[string]any{"type": "integer", "description": "新しい順に表示する件数（一覧の時だけ。0 または省略は全部）"},
		}, "project"),
		run: runRuns,
	},
	"oll_task": {
		description: "Projectのタスク（段階の並び）を実行する。段階ごとに保存し、失敗した段階で止まる。resume が true なら保存から続き（成功済みの段階は飛ばす）。結果は保存（段階ごとの状態・出力・エラー）をJSONで返す。",
		schema: objectSchema(map[string]any{
			"project":  stringProp("Projectのフォルダ"),
			"task":     stringProp("タスクの識別子（tasks/<識別子>.task.json）"),
			"input":    map[string]any{"type": "object", "description": "タスクの最初の入力（新規のみ。resume と同時には使えない）"},
			"resume":   map[string]any{"type": "boolean", "description": "保存から続きを実行する"},
			"parallel": map[string]any{"type": "integer", "description": "同時に実行する段階の数（1以上。省くと1）"},
		}, "project", "task"),
		run: runTask,
	},
	"oll_task_list": {
		description: "Projectのタスクの一覧を返す（段階数と保存の進み。定義の誤りも表示）。",
		schema:      objectSchema(map[string]any{"project": stringProp("Projectのフォルダ")}, "project"),
		run:         runTaskList,
	},
	"oll_bench_compare": {
		description: "2回のベンチの結果ファイルを比べ、合格数の差・改善・悪化・変化なし・片方だけにある問題を返す。読むだけで、何も変えない。",
		schema: objectSchema(map[string]any{
			"base":    stringProp("基準の結果ファイル（JSON）"),
			"compare": stringProp("比べる結果ファイル（JSON）"),
		}, "base", "compare"),
		run: runBenchCompare,
	},
	"oll_task_history": {
		description: "タスクの保存の履歴（reset で移した前の保存）を新しい順に返す。読むだけで、何も変えない。",
		schema: objectSchema(map[string]any{
			"project": stringProp("Projectのフォルダ"),
			"task":    stringProp("タスクの識別子"),
		}, "project", "task"),
		run: runTaskHistory,
	},
	"oll_task_plan": {
		description: "タスクを実行せずに、同時に動く段階の波（use に従う）を返す。保存も実行記録も作らない。",
		schema: objectSchema(map[string]any{
			"project": stringProp("Projectのフォルダ"),
			"task":    stringProp("タスクの識別子"),
		}, "project", "task"),
		run: runTaskPlan,
	},
	"oll_check": {
		description: "Projectの全ての入口を読み、Flowの検査（外部参照の解決を含む）の結果を返す。",
		schema:      objectSchema(map[string]any{"project": stringProp("Projectのフォルダ")}, "project"),
		run:         checkProject,
	},
}

// {"責務":{"Serve":"標準入力から要求を1行ずつ読み、応答を標準出力へ書く（MCPのstdio）"},
//
//	"処理":["1行を1つのJSON-RPC要求として読む","通知（番号なし）には応答しない","要求ごとに応答を1行で書く",
//	  "JSONとして読めない行には誤りの応答を返し、続ける"],
//	"引数":{"in":"要求の入力（標準入力）","out":"応答の出力（標準出力。これ以外を書かない）"},
//	"エラー":{"error":"入出力の失敗"}}
func Serve(in io.Reader, out io.Writer) error {
	sc := bufio.NewScanner(in)
	sc.Buffer(make([]byte, 0, 64*1024), 16*1024*1024)
	enc := json.NewEncoder(out)
	for sc.Scan() {
		line := bytes.TrimSpace(sc.Bytes())
		if len(line) == 0 {
			continue
		}
		var req request
		if err := json.Unmarshal(line, &req); err != nil {
			if err := enc.Encode(response{JSONRPC: "2.0", ID: json.RawMessage("null"),
				Error: &rpcError{Code: -32700, Message: "JSONとして読めません"}}); err != nil {
				return err
			}
			continue
		}
		if len(req.ID) == 0 {
			continue
		}
		if err := enc.Encode(handle(req)); err != nil {
			return err
		}
	}
	return sc.Err()
}

// {"責務":{"handle":"1つの要求を処理し、応答を作る"},
//
//	"処理":["initialize・ping・tools/list・tools/call を扱う","未知のメソッドは誤りにする","ツールの失敗は、誤りではなく isError の結果にする"],
//	"引数":{"req":"要求"},"戻り値":{"res":"応答"}}
func handle(req request) response {
	res := response{JSONRPC: "2.0", ID: req.ID}
	switch req.Method {
	case "initialize":
		res.Result = map[string]any{
			"protocolVersion": protocolVersion,
			"capabilities":    map[string]any{"tools": map[string]any{}},
			"serverInfo":      map[string]any{"name": "open-llm-learner", "version": serverVersion},
		}
	case "ping":
		res.Result = map[string]any{}
	case "tools/list":
		res.Result = map[string]any{"tools": toolList()}
	case "tools/call":
		var p struct {
			Name      string          `json:"name"`
			Arguments json.RawMessage `json:"arguments"`
		}
		if err := json.Unmarshal(req.Params, &p); err != nil {
			res.Error = &rpcError{Code: -32602, Message: "params を読めません"}
			break
		}
		t, ok := tools[p.Name]
		if !ok {
			res.Error = &rpcError{Code: -32602, Message: fmt.Sprintf("未知のツール %q", p.Name)}
			break
		}
		args, err := parseArgs(p.Arguments)
		if err != nil {
			res.Result = toolResult{Content: []textContent{{Type: "text", Text: err.Error()}}, IsError: true}
			break
		}
		text, err := t.run(args)
		if err != nil {
			text = err.Error()
		}
		res.Result = toolResult{Content: []textContent{{Type: "text", Text: text}}, IsError: err != nil}
	default:
		res.Error = &rpcError{Code: -32601, Message: "未対応のメソッド: " + req.Method}
	}
	return res
}

// {"責務":{"parseArgs":"ツールの引数（JSON）をオブジェクトにする（空なら空のオブジェクト）"},
//
//	"引数":{"raw":"引数のJSON"},"戻り値":{"args":"引数"},"エラー":{"error":"オブジェクトでない"}}
func parseArgs(raw json.RawMessage) (map[string]any, error) {
	args := map[string]any{}
	if len(raw) == 0 || string(raw) == "null" {
		return args, nil
	}
	if err := json.Unmarshal(raw, &args); err != nil {
		return nil, fmt.Errorf("引数はJSONのオブジェクトにしてください: %w", err)
	}
	return args, nil
}

// {"責務":{"toolList":"公開するツールを、名前順の一覧（MCPの tools/list の形）にする"},"戻り値":{"list":"ツールの一覧"}}
func toolList() []map[string]any {
	names := make([]string, 0, len(tools))
	for n := range tools {
		names = append(names, n)
	}
	sort.Strings(names)
	list := make([]map[string]any, 0, len(names))
	for _, n := range names {
		list = append(list, map[string]any{"name": n, "description": tools[n].description, "inputSchema": tools[n].schema})
	}
	return list
}

// {"責務":{"objectSchema":"必須欄と説明を持つ、オブジェクトの入力の形を作る"},
//
//	"引数":{"props":"項目の形","required":"必須の項目名"},"戻り値":{"schema":"JSON Schema"}}
func objectSchema(props map[string]any, required ...string) map[string]any {
	return map[string]any{"type": "object", "properties": props, "required": required}
}

// {"責務":{"stringProp":"文字列の項目の形（説明つき）を作る"},"引数":{"desc":"説明"},"戻り値":{"prop":"項目の形"}}
func stringProp(desc string) map[string]any {
	return map[string]any{"type": "string", "description": desc}
}

// {"責務":{"requireString":"引数の文字列を取り出し、空なら誤りにする"},
//
//	"引数":{"args":"引数","key":"項目名"},"戻り値":{"s":"値"},"エラー":{"error":"無い・空・文字列でない"}}
func requireString(args map[string]any, key string) (string, error) {
	s, ok := args[key].(string)
	if !ok || s == "" {
		return "", fmt.Errorf("%s を文字列で指定してください", key)
	}
	return s, nil
}

// {"責務":{"runFlow":"oll_run: 入口のFlowを実行し、結果の本文を返す"},
//
//	"処理":["project・entry・input を取り出す","cli.RunProject と同じ手順で実行する（制限時間は10分）"],
//	"引数":{"args":"引数"},"戻り値":{"text":"結果（JSON）"},"エラー":{"error":"Projectの誤り・MODの誤り・実行の失敗"}}
func runFlow(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	entry := "default"
	if e, ok := args["entry"].(string); ok && e != "" {
		entry = e
	}
	input, _ := args["input"].(map[string]any)
	if input == nil {
		input = map[string]any{}
	}
	var buf bytes.Buffer
	err = cli.RunProject(cli.RunOptions{ProjectDir: dir, Entry: entry, Input: input, Timeout: 10 * time.Minute}, &buf)
	return buf.String(), err
}

// {"責務":{"runBench":"oll_bench: ベンチマークを実行し、概要と保存先を返す"},
//
//	"処理":["project・suite・capability を取り出す（能力の既定は llm.chat）","cli.RunBench と同じ手順で実行する（制限時間は30分）"],
//	"引数":{"args":"引数"},"戻り値":{"text":"概要（合格数・保存先）"},"エラー":{"error":"定義・Project・束縛・保存の失敗"}}
func runBench(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	suite, err := requireString(args, "suite")
	if err != nil {
		return "", err
	}
	capability := "llm.chat"
	if c, ok := args["capability"].(string); ok && c != "" {
		capability = c
	}
	var buf bytes.Buffer
	err = cli.RunBench(cli.BenchOptions{ProjectDir: dir, SuitePaths: []string{suite}, Capability: capability, Timeout: 30 * time.Minute}, &buf)
	return buf.String(), err
}

// {"責務":{"runRuns":"oll_runs: 実行記録の一覧、または識別子の1件を本文で返す（cli.ListRuns と同じ手順）"},
//
//	"処理":["project と任意の id を取り出す","cli.ListRuns で一覧か1件を書く"],
//	"引数":{"args":"引数"},"戻り値":{"text":"一覧の表、または1件のJSON"},"エラー":{"error":"Projectを開けない・記録が読めない・識別子が無い"}}
func runRuns(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	id, _ := args["id"].(string)
	task, _ := args["task"].(string)
	stage, _ := args["stage"].(string)
	limit := 0
	if n, ok := args["limit"].(float64); ok && n > 0 {
		limit = int(n)
	}
	var buf bytes.Buffer
	err = cli.ListRunsFiltered(dir, id, cli.RunFilter{Task: task, Stage: stage, Limit: limit}, &buf)
	return buf.String(), err
}

// {"責務":{"runTask":"oll_task: タスクを実行し、保存をJSONで返す（cli.RunTask と cli.TaskStatus と同じ手順）"},
//
//	"処理":["project・task・任意の input・resume を取り出す","cli.RunTask で段階を実行する","実行の結果に関わらず、保存をJSONで返す"],
//	"引数":{"args":"引数"},"戻り値":{"text":"保存のJSON"},"エラー":{"error":"Projectを開けない・タスクの誤り・段階の失敗"}}
func runTask(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	id, err := requireString(args, "task")
	if err != nil {
		return "", err
	}
	opts := cli.TaskOptions{ProjectDir: dir, TaskID: id, Timeout: 30 * time.Minute}
	if v, ok := args["input"].(map[string]any); ok {
		opts.Input = v
	}
	opts.Resume, _ = args["resume"].(bool)
	if n, ok := args["parallel"].(float64); ok && n >= 1 {
		opts.Parallel = int(n)
	}
	var discard bytes.Buffer
	runErr := cli.RunTask(opts, &discard)
	var buf bytes.Buffer
	if err := cli.TaskStatus(dir, id, &buf); err != nil {
		return "", errors.Join(runErr, err)
	}
	return buf.String(), runErr
}

// {"責務":{"runTaskList":"oll_task_list: タスクの一覧を本文で返す（cli.TaskList と同じ手順）"},
//
//	"引数":{"args":"引数"},"戻り値":{"text":"一覧の表"},"エラー":{"error":"Projectを開けない・一覧が読めない"}}
func runTaskList(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	var buf bytes.Buffer
	err = cli.TaskList(dir, &buf)
	return buf.String(), err
}

// {"責務":{"runBenchCompare":"oll_bench_compare: 2つのベンチの結果ファイルの差を本文で返す（cli.CompareBenchFiles と同じ手順。読むだけ）"},
//
//	"引数":{"args":"引数（base・compare のファイル）"},"戻り値":{"text":"合格数の差と分類"},"エラー":{"error":"引数が無い・ファイルが読めない・JSONが壊れている"}}
func runBenchCompare(args map[string]any) (string, error) {
	base, err := requireString(args, "base")
	if err != nil {
		return "", err
	}
	compare, err := requireString(args, "compare")
	if err != nil {
		return "", err
	}
	var buf bytes.Buffer
	err = cli.CompareBenchFiles(base, compare, &buf)
	return buf.String(), err
}

// {"責務":{"runTaskHistory":"oll_task_history: タスクの保存の履歴を本文で返す（cli.TaskHistory と同じ手順。読むだけ）"},
//
//	"引数":{"args":"引数"},"戻り値":{"text":"履歴の一覧、または「履歴はありません」"},"エラー":{"error":"Projectを開けない・識別子が無い"}}
func runTaskHistory(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	id, err := requireString(args, "task")
	if err != nil {
		return "", err
	}
	var buf bytes.Buffer
	err = cli.TaskHistory(dir, id, &buf)
	return buf.String(), err
}

// {"責務":{"runTaskPlan":"oll_task_plan: 段階の波を本文で返す（cli.TaskPlan と同じ手順。実行しない）"},
//
//	"引数":{"args":"引数"},"戻り値":{"text":"波の表示"},"エラー":{"error":"Projectを開けない・定義が読めない"}}
func runTaskPlan(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	id, err := requireString(args, "task")
	if err != nil {
		return "", err
	}
	var buf bytes.Buffer
	err = cli.TaskPlan(dir, id, &buf)
	return buf.String(), err
}

// {"責務":{"checkProject":"oll_check: Projectの全ての入口を検査し、結果の本文を返す（cli.CheckProject と同じ手順）"},
//
//	"引数":{"args":"引数"},"戻り値":{"text":"入口ごとの結果"},"エラー":{"error":"Projectを開けない・検査の誤り"}}
func checkProject(args map[string]any) (string, error) {
	dir, err := requireString(args, "project")
	if err != nil {
		return "", err
	}
	var buf bytes.Buffer
	err = cli.CheckProject(dir, &buf)
	return buf.String(), err
}
