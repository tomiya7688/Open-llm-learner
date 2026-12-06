# MOD Protocol v1

> 目的: GoのCoreとMODの間の、stdio + NDJSONによる通信仕様を定める。
> 状態: 基準仕様（baseline）
> 最終確認日: 2026-12-04

Status: **baseline specification**

MOD Protocol v1 is the local process protocol between the Go Core and MODs.

## Transport

- Transport: standard input / standard output.
- Encoding: UTF-8.
- Framing: NDJSON; exactly one JSON object per line.
- `stdout` is reserved for protocol messages.
- Human-readable logs must go to `stderr` or be emitted as protocol `event` messages.
- Large payloads should not be embedded in protocol messages; pass references instead.

The Core may terminate a MOD that writes invalid protocol data to stdout.

## Process lifetime

A MOD process is normally long-lived for the duration of a project/run session and may serve multiple invocations.

The Core starts the process, performs the handshake, invokes actions as needed, and finally requests shutdown.

## Handshake

Core -> MOD:

```json
{"type":"hello","protocols":["1.0"],"core":{"version":"0.1.0"}}
```

MOD -> Core:

```json
{"type":"hello","protocol":"1.0","mod":{"id":"official.file","version":"0.1.0"}}
```

The returned MOD id/version must match the loaded package manifest.

If no compatible protocol exists, the MOD exits with a non-zero status after returning an error when possible.

## Invocation

Core -> MOD:

```json
{
  "type":"invoke",
  "id":"inv-001",
  "action":"read_text",
  "input":{"path":"README.md"}
}
```

`id` is unique for an active invocation in the process.

A MOD may execute multiple invocations concurrently if its manifest declares that capability. Otherwise the Core serializes invocations for that MOD.

## Events

MOD -> Core:

```json
{
  "type":"event",
  "id":"inv-001",
  "event":"progress",
  "data":{"current":18,"total":30}
}
```

Common event names include:

- `progress`
- `log`
- `metric`
- `preview`
- `status`

Event payloads are opaque to the Core except for generic display/recording behavior.

Events are telemetry in v1 and are not Flow edge values.

## Result

MOD -> Core:

```json
{
  "type":"result",
  "id":"inv-001",
  "output":{"text":"..."}
}
```

Exactly one terminal message is allowed for an invocation.

## Error

MOD -> Core:

```json
{
  "type":"error",
  "id":"inv-001",
  "error":{
    "code":"FILE_NOT_FOUND",
    "message":"README.md was not found",
    "details":{}
  }
}
```

Error codes are owned by the MOD unless reserved by the protocol.

## Cancellation

Core -> MOD:

```json
{"type":"cancel","id":"inv-001"}
```

A cooperative MOD should stop the invocation and answer:

```json
{"type":"cancelled","id":"inv-001"}
```

If the MOD does not stop within the Core's cancellation grace period, the Core may terminate the process.

Timeout is enforced by the Core and may use the same cancellation path before forced termination.

## MOD-to-Core calls

A MOD may request another capability through the Core. This is the mechanism used by Runner-hosted scripts and composite MODs.

MOD -> Core:

```json
{
  "type":"call",
  "id":"call-001",
  "parent":"inv-001",
  "target":{"capability":"filesystem.read_text"},
  "input":{"path":"src/main.go"}
}
```

The target may alternatively name a specific provider:

```json
{
  "type":"call",
  "id":"call-002",
  "parent":"inv-001",
  "target":{"mod":"official.file","action":"read_text"},
  "input":{"path":"src/main.go"}
}
```

The Core resolves capability bindings, checks project permissions, invokes the target MOD, and returns one of:

```json
{"type":"call_result","id":"call-001","output":{"text":"..."}}
```

or

```json
{"type":"call_error","id":"call-001","error":{"code":"PERMISSION_DENIED","message":"...","details":{}}}
```

A MOD must not bypass the Core when it expects project permission enforcement.

## Shutdown

Core -> MOD:

```json
{"type":"shutdown"}
```

MOD -> Core:

```json
{"type":"shutdown_ack"}
```

The Core may terminate the process if it does not exit after acknowledgement within a grace period.

## Reserved protocol errors

The Core may use these generic error codes:

- `INVALID_REQUEST`
- `PROTOCOL_ERROR`
- `PERMISSION_DENIED`
- `CAPABILITY_NOT_FOUND`
- `ACTION_NOT_FOUND`
- `CANCELLED`
- `TIMEOUT`
- `MOD_TERMINATED`

## Compatibility

Protocol major version changes may be breaking.

Protocol minor version changes must remain backward compatible within the same major version.

The handshake selects a mutually supported version.

## 実装状況（2026-12-05）

- `core/internal/protocol`: NDJSONの読み書き、メッセージの種別と必須欄の検査。
- `core/internal/mod`: MODプロセスの起動、hello交換（版と識別子の確認）、invoke・result・error、期限切れと取消し（cancel → cancelled、猶予後は停止、TIMEOUT）、shutdown、MODからのcallの受け口。
  - MODは専用のプロセスグループで起動する（Unix系）。猶予を過ぎたら、MODの子孫（command.run の子など）を含むグループ全体を強制終了する。Unix以外では本体だけを止める。
- `core/internal/manifest`: mod.jsonの読み込みと必須欄の検査（concurrencyの既定は serial）。
- `core/internal/permission`: 権限の付与・取消し。呼出の前に、MODの宣言した権限が全て付与されているかを確かめる（不足は PERMISSION_DENIED）。
- `core/internal/host`: 登録されたMODの解決、能力名の束縛（プロジェクトの選択）、依存の確認（依存に無い呼出は PERMISSION_DENIED、自己呼出は INVALID_REQUEST）、MOD間のcallの中継。
- `core/internal/flow`: Flowの検査と実行（start・end・mod・branch、制限時間、取消し）。詳細は [Flow v1 Draft](flow-v1-draft.md) の実装状況を参照。
- `core/internal/project`: Projectフォルダの作成・開く・保存（project.json の形式名と版の検査、参照先ファイルの存在確認、保存は一時ファイル経由）、MODの探索（project の packages/mods → 利用者 → 公式 mods/ の順、同じidは先を採る）、能力の束縛。詳細は [Project Format v1](project-format-v1.md) の実装状況を参照。
- 参照用MOD: `core/cmd/mods/file`（official.file、read_text）、`core/cmd/mods/text`（official.text、upper）、`core/cmd/mods/llm`（official.llm、chat：OpenAI互換の `/v1/chat/completions` を呼ぶ。権限 host.network が必要。上限到達で本文が空なら CONTENT_EMPTY）。実モデル（Qwen3.6-35B-A3B Q8_0、llama-server、CPU）で、Flow経由の応答を確認済み（`OLL_LLM_ENDPOINT` を指定した試験）。`mods/` の mod.json と対応する。試験 `core/internal/demo` は、2つのMODをビルドし、権限の有無を確かめた上で、多段のFlowを実行する。
- イベントの受け取り: `core/internal/event` で、呼出しの文脈に受け口（Sink）を載せる。`mod.Process` は、呼出し番号ごとに受け口を持ち、そのMODのイベントを届いた順に渡す（他の呼出しへは混ざらない）。Flow はmodノードごとに集め（上限は1ノード200件、超えた分は件数だけ数える）、実行記録の `node_events` へ残す。イベントは記録のみで、Flowのデータ値にはならない。
- MOD側の送り方: Go の MOD は `modsdk.Emit(ctx, 名前, 内容)` で、処理中の呼出しにイベントを送ります（呼出しの文脈の外で使うと誤り）。`official.llm` は要求の前後に `status` を送ります。
- 未実装: Flowの状態の外への公開（実行中の表示）、mod:// による起動、既定の権限付与の画面、Pythonなど他言語のMOD。
  - MODが別のMODを呼んだ時（call）の、呼ばれた側のイベントは、呼出し元の記録には入らない。
