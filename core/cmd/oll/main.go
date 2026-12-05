// コマンド「oll」。Projectを指定してFlowを実行する（oll run）。
// 設計: docs/project-format-v1.md・docs/mod-protocol-v1.md
package main

import (
	"fmt"
	"os"

	"github.com/tomiya7688/open-llm-learner/core/internal/cli"
)

// {"責務":{"main":"引数を読み、run を実行する。失敗は終了コード1で報告する"},
//
//	"処理":["最初の引数が run か確かめる","指定を読み、Projectを実行する"]}
func main() {
	if len(os.Args) < 2 || os.Args[1] != "run" {
		fmt.Fprintln(os.Stderr, "使い方: oll run [--entry 名前] [--input JSON] [--user-mods DIR] [--official-mods DIR] <projectフォルダ>")
		os.Exit(2)
	}
	opts, err := cli.ParseRunArgs(os.Args[2:], os.Stderr)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	if err := cli.RunProject(opts, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, "エラー:", err)
		os.Exit(1)
	}
}
