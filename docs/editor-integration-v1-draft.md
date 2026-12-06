# Editor Integration v1 Draft

> 目的: VS Code の Copilot（Agent 機能）などのエディタから、Open LLM Learner の Project を実行・検査・ベンチマークできるようにする仕様を定める。
> 状態: ドラフト（最小版を実装済み。VS Code 上の実機確認は未実施）
> 最終確認日: 2026-12-05

Status: **draft**

## 要約

`oll mcp` は、MCP（Model Context Protocol）のサーバーを標準入出力（stdio）で動かします。エディタの Agent 機能は、このサーバーのツールを呼んで Project を動かせます。公開するのは次の 5 つだけです。`oll_run`（入口の Flow を実行）、`oll_bench`（ベンチマークを実行し、結果を保存）、`oll_check`（全ての入口の Flow を検査）、`oll_runs`（実行記録の一覧と1件の表示）、`oll_task`（タスクの段階を実行し、保存を返す。失敗した段階で止まり、`resume` で続きから）。MOD の権限は、`oll run` と同じく project.json の宣言と付与に従います。

## 1. 位置づけ

- エディタからの呼出しは、コマンドラインの `oll run`・`oll bench` と同じ処理を通ります。別の経路は作りません。
- 通信は手元のプロセス間（stdio）だけです。ネットワークの口は開けません。
- 利用者の Project の中身を読み書きするので、サーバーを起動する場所は利用者が決めます。

## 2. 起動

```text
oll mcp
```

標準出力は MCP の応答だけに使います。ログは標準エラーへ出します。

### VS Code の設定（例）

VS Code の `.vscode/mcp.json`（ワークスペースの設定）に次のように書きます。`oll` が PATH にあることが前提です。

```json
{
  "servers": {
    "oll": {
      "type": "stdio",
      "command": "oll",
      "args": ["mcp"]
    }
  }
}
```

## 3. ツール

| 名前 | 引数 | 内容 |
| --- | --- | --- |
| `oll_run` | `project`（必須）・`entry`・`input`（JSONのオブジェクト） | 入口の Flow を実行し、結果を返す。制限時間は10分 |
| `oll_bench` | `project`・`suite`（必須）・`capability`（既定 `llm.chat`） | ベンチマークを実行し、概要と保存先を返す。結果は `results/benchmarks` に保存。制限時間は30分 |
| `oll_bench_compare` | `base`・`compare`（必須） | 2回のベンチの結果ファイルを比べ、合格数の差と改善・悪化・変化なし・片方だけの問題を返す。読むだけ |
| `oll_check` | `project`（必須） | 全ての入口を読み、検査の結果（外部参照の解決を含む）を返す |
| `oll_runs` | `project`（必須）・`id`（任意）・`task`・`stage`・`limit`（一覧の時だけ） | `id` を省くと実行記録の一覧（識別子・状態・入口・開始）。指定すると1件をJSONで返す。ノードごとの状態・時刻・エラー・MODのイベントを含む |
| `oll_task` | `project`・`task`（必須）・`input`（新規のみ）・`resume`（任意） | タスクの段階を実行し、保存（段階ごとの状態・出力・エラー）をJSONで返す。`input` と `resume` は同時に使えない。`parallel` は同時に実行する段階の数（1以上、省くと1）。段階が失敗しても保存を返し、ツールの結果は失敗になる。制限時間は30分
| `oll_task_list` | `project`（必須） | タスクの一覧（段階数と保存の進み）を返す。定義の誤りは「定義の誤り」と表示する |
| `oll_task_plan` | `project`・`task`（必須） | 実行せずに、同時に動く段階の波を返す。保存も実行記録も作らない |
| `oll_task_history` | `project`・`task`（必須） | タスクの保存の履歴（reset で移した前の保存）を新しい順に返す。読むだけ |

ツールの失敗は、MCP の `isError` の結果として返します。取り違えを避けるため、JSON-RPC の誤りは、未知のツール・未知のメソッド・壊れた行にだけ使います。

## 4. プロトコル

- 対応する MCP の版: `2024-11-05`。
- 対応するメソッド: `initialize`・`ping`・`tools/list`・`tools/call`。通知（番号の無い要求）には応答しません。
- 1行に1つの JSON-RPC の要求を書き、応答も1行で返します。

## 5. 安全の決まり

- サーバーは、起動した利用者の権限で動きます。MOD が実行されるので、信頼できない Project を開かないでください。
- 権限は project.json の宣言と付与で決まります。エディタからの要求で権限を増やす手段はありません。
- `suite` は、Project の外のファイルも指せます（ベンチマーク定義は Project の外に置いてもよい）。結果は必ず Project の `results/benchmarks` に保存します。

## 6. 実装状況（2026-12-05）

- `core/internal/mcpserver`: stdio の JSON-RPC、9 つのツール、誤りの扱い。試験では、初期化・ツール一覧（9 つ）・実行と検査・実行記録の一覧と1件・失敗と誤りの応答を確かめています。
- `core/cmd/oll`: `oll mcp` の副命令。

## 7. 未実装（後の単位）

- VS Code での実機確認（この環境では VS Code を動かしていません）。
- 進行の通知（長い実行の途中経過）。
- 結果の Model 記録への紐付け、Project の作成・編集をツールから行うこと。
- 他のエディタ（JetBrains など）向けの設定例。
