// コマンド「oll」。Projectの実行（oll run）、ベンチマーク（oll bench）、エディタ連携のMCPサーバー（oll mcp）。
// 設計: docs/project-format-v1.md・docs/mod-protocol-v1.md・docs/benchmark-v1-draft.md
package main

import (
	"fmt"
	"os"

	"github.com/tomiya7688/open-llm-learner/core/internal/cli"
	"github.com/tomiya7688/open-llm-learner/core/internal/mcpserver"
)

// {"責務":{"usage":"使い方を標準エラーに表示する"},"処理":["利用できる副命令と主な指定を1行ずつ示す"]}
func usage() {
	fmt.Fprintln(os.Stderr, "使い方:")
	fmt.Fprintln(os.Stderr, "  oll run [--entry 名前] [--input JSON] [--user-mods DIR] [--official-mods DIR] <projectフォルダ>")
	fmt.Fprintln(os.Stderr, "  oll bench --suite 定義.json [--suite 別の定義.json ...] [--capability llm.chat] [--judge-capability llm.judge] [--user-mods DIR] [--official-mods DIR] [--timeout 30m] <projectフォルダ>")
	fmt.Fprintln(os.Stderr, "  oll bench --resume <途中結果.json> --suite 定義.json [--timeout 30m] <projectフォルダ>   （制限時間で止まった続きを解く）")
	fmt.Fprintln(os.Stderr, "  oll check <projectフォルダ>   （全ての入口の Flow を検査する）")
	fmt.Fprintln(os.Stderr, "  oll bench-compare <基準の結果ファイル> <比べる結果ファイル>   （2回のベンチの合否の差）")
	fmt.Fprintln(os.Stderr, "  oll bench-compare --latest <projectフォルダ> <問題集id>      （同じ問題集の直近2回の差）")
	fmt.Fprintln(os.Stderr, "  oll bench-table <結果ファイル> <結果ファイル> [...]   （複数のベンチの合否を1つの表にする）")
	fmt.Fprintln(os.Stderr, "  oll mod-digest <MODパッケージのフォルダ>   （project.json の digest に書く要約を表示）")
	fmt.Fprintln(os.Stderr, "  oll runs [--task ID] [--stage 名前] [--limit N] <projectフォルダ> [実行の識別子]   （実行記録の一覧、または1件のJSON）")
	fmt.Fprintln(os.Stderr, "  oll task list <projectフォルダ>")
	fmt.Fprintln(os.Stderr, "  oll task plan <projectフォルダ> <タスクID>   （実行せずに、同時に動く段階の波を表示）")
	fmt.Fprintln(os.Stderr, "  oll task history <projectフォルダ> <タスクID>   （reset で移した前の保存を新しい順に）")
	fmt.Fprintln(os.Stderr, "  oll task restore <projectフォルダ> <タスクID> <履歴のファイル名>   （履歴の保存を現在の保存へ戻す。現在の保存は履歴へ移す）")
	fmt.Fprintln(os.Stderr, "  oll pause [--pause-file 印のパス] [--user-mods DIR] [--official-mods DIR] <projectフォルダ>   （実行中の学習を次の反復の境目で一時停止する）")
	fmt.Fprintln(os.Stderr, "  oll resume [--pause-file 印のパス] [--user-mods DIR] [--official-mods DIR] <projectフォルダ>   （一時停止を解き、停止点から再開できるようにする）")
	fmt.Fprintln(os.Stderr, "  oll task run [--input JSON | --resume] [--parallel N] [--user-mods DIR] [--official-mods DIR] <projectフォルダ> <タスクID>")
	fmt.Fprintln(os.Stderr, "  oll task status <projectフォルダ> <タスクID>   （段階の保存をJSONで表示）")
	fmt.Fprintln(os.Stderr, "  oll task reset <projectフォルダ> <タスクID>   （保存を消し、次の実行を新しく始める）")
	fmt.Fprintln(os.Stderr, "  oll mcp   （エディタ連携: MCPサーバーを標準入出力で動かす）")
}

// {"責務":{"main":"副命令を選び、引数を読んで実行する。失敗は終了コード1、使い方の誤りは2で報告する"},
//
//	"処理":["最初の引数で run か bench を選ぶ（それ以外は使い方を出す）","指定を読み、対応する処理を実行する"]}
func main() {
	if len(os.Args) < 2 {
		usage()
		os.Exit(2)
	}
	switch os.Args[1] {
	case "run":
		opts, err := cli.ParseRunArgs(os.Args[2:], os.Stderr)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		if err := cli.RunProject(opts, os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "check":
		if len(os.Args) != 3 {
			fmt.Fprintln(os.Stderr, "使い方: oll check <projectフォルダ>")
			os.Exit(2)
		}
		if err := cli.CheckProject(os.Args[2], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "runs":
		dir, id, f, err := cli.ParseRunsArgs(os.Args[2:], os.Stderr)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		if err := cli.ListRunsFiltered(dir, id, f, os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "task":
		runTaskCommand(os.Args[2:])
	case "pause", "resume":
		os.Exit(runControlCommand(os.Args[1], os.Args[2:]))
	case "mcp":
		if err := mcpserver.Serve(os.Stdin, os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "bench":
		opts, err := cli.ParseBenchArgs(os.Args[2:], os.Stderr)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		if err := cli.RunBench(opts, os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "mod-digest":
		if len(os.Args) != 3 {
			fmt.Fprintln(os.Stderr, "使い方: oll mod-digest <MODパッケージのフォルダ>")
			os.Exit(2)
		}
		if err := cli.ModDigest(os.Args[2], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "bench-table":
		if len(os.Args) < 4 {
			fmt.Fprintln(os.Stderr, "使い方: oll bench-table <結果ファイル> <結果ファイル> [...]")
			os.Exit(2)
		}
		if err := cli.BenchTable(os.Args[2:], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "bench-compare":
		if len(os.Args) == 5 && os.Args[2] == "--latest" {
			if err := cli.CompareLatestBench(os.Args[3], os.Args[4], os.Stdout); err != nil {
				fmt.Fprintln(os.Stderr, "エラー:", err)
				os.Exit(1)
			}
			return
		}
		if len(os.Args) != 4 {
			fmt.Fprintln(os.Stderr, "使い方: oll bench-compare <基準の結果ファイル> <比べる結果ファイル>")
			os.Exit(2)
		}
		if err := cli.CompareBenchFiles(os.Args[2], os.Args[3], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	default:
		usage()
		os.Exit(2)
	}
}

// {"責務":{"runTaskCommand":"oll task の run・status を読み、対応する処理を実行する"},
//
//	"処理":["最初の引数で run・status・reset を選ぶ（それ以外は使い方を出して終了コード2）","run は指定を読んで実行、status は保存を表示、reset は保存を消す"],
//	"引数":{"args":"task の後ろの引数"}}
func runTaskCommand(args []string) {
	if len(args) < 1 {
		fmt.Fprintln(os.Stderr, "使い方: oll task run|status|reset|list|history|plan ...")
		os.Exit(2)
	}
	switch args[0] {
	case "run":
		opts, err := cli.ParseTaskRunArgs(args[1:], os.Stderr)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		if err := cli.RunTask(opts, os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "reset":
		if len(args) != 3 {
			fmt.Fprintln(os.Stderr, "使い方: oll task reset <projectフォルダ> <タスクID>")
			os.Exit(2)
		}
		if err := cli.ResetTask(args[1], args[2], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "status":
		if len(args) != 3 {
			fmt.Fprintln(os.Stderr, "使い方: oll task status <projectフォルダ> <タスクID>")
			os.Exit(2)
		}
		if err := cli.TaskStatus(args[1], args[2], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "restore":
		if len(args) != 4 {
			fmt.Fprintln(os.Stderr, "使い方: oll task restore <projectフォルダ> <タスクID> <履歴のファイル名>")
			os.Exit(2)
		}
		if err := cli.TaskRestore(args[1], args[2], args[3], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "history":
		if len(args) != 3 {
			fmt.Fprintln(os.Stderr, "使い方: oll task history <projectフォルダ> <タスクID>")
			os.Exit(2)
		}
		if err := cli.TaskHistory(args[1], args[2], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "plan":
		if len(args) != 3 {
			fmt.Fprintln(os.Stderr, "使い方: oll task plan <projectフォルダ> <タスクID>")
			os.Exit(2)
		}
		if err := cli.TaskPlan(args[1], args[2], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	case "list":
		if len(args) != 2 {
			fmt.Fprintln(os.Stderr, "使い方: oll task list <projectフォルダ>")
			os.Exit(2)
		}
		if err := cli.TaskList(args[1], os.Stdout); err != nil {
			fmt.Fprintln(os.Stderr, "エラー:", err)
			os.Exit(1)
		}
	default:
		fmt.Fprintln(os.Stderr, "使い方: oll task run|status|reset|list|history|plan ...")
		os.Exit(2)
	}
}

// {"責務":{"runControlCommand":"oll pause・oll resume を解析して実行し、終了コードを返す"},
//
//	"処理":["引数を解析し、誤りなら誤りを表示して 2 を返す","実行し、失敗なら 1 を返す","成功なら 0 を返す"],
//	"引数":{"name":"副命令の名前（pause または resume）","args":"副命令の後ろの引数"},
//	"戻り値":{"code":"終了コード"}}
func runControlCommand(name string, args []string) int {
	opts, err := cli.ParseControlArgs(name, args, os.Stderr)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 2
	}
	if err := cli.RunControl(opts, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, "エラー:", err)
		return 1
	}
	return 0
}
