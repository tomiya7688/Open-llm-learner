# Flow v1 Draft

> 目的: Core非依存のFlow（Node・Edge・状態など）の仕様案とJSON形式を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-05

Status: **draft**

The Flow specification is intentionally domain-neutral. Terms such as LLM, training, image generation, and agent do not belong to the Core Flow model.

The canonical Flow serialization is **JSON only**.

## 1. Core concepts

Flow v1 is built from five concepts:

- Node
- Port
- Edge
- State
- Control

## 2. Node

A Node is an executable unit in a Flow.

Two categories are currently planned:

### MOD Node

Invokes an API exposed by a MOD.

Example:

```json
{
  "id": "read_source",
  "type": "mod",
  "mod": "official.file",
  "action": "read_text"
}
```

### Core control nodes

The initial control set is intentionally small:

- start;
- end;
- branch;
- loop;
- set;
- get;
- flow.call.

Domain-specific nodes should not be added to the Core.

## 3. Port

A Node exposes input and output ports.

Example:

```json
{
  "inputs": {
    "path": { "type": "string" },
    "encoding": { "type": "string", "optional": true }
  },
  "outputs": {
    "text": { "type": "string" }
  }
}
```

### Basic values

Flow v1 should support JSON-compatible values:

- null;
- boolean;
- integer;
- number;
- string;
- array;
- object.

A reference value should also exist for large or externally managed artifacts.

Example:

```json
{
  "$ref": "artifact://example-id"
}
```

The Core transports the reference but does not need to understand whether it points to a model, image, dataset, or another resource.

## 4. Edge

An Edge connects outputs to inputs.

```json
{
  "edges": [
    {
      "from": "read_file.text",
      "to": "process.input"
    }
  ]
}
```

Data dependencies also imply execution dependencies.

A Node becomes runnable when all required inputs and explicit dependencies are ready.

For ordering without a data dependency, a Node may declare:

```json
{
  "after": ["previous_node"]
}
```

## 5. Parallel execution

No dedicated parallel node is required in v1.

If two nodes become runnable at the same time and have no dependency between them, the Core may execute them concurrently.

```text
      A
     / \
    B   C
     \ /
      D
```

After A completes, B and C may run concurrently. D runs when its dependencies are complete.

## 6. Branch

The Core should support basic conditional branching.

Initial comparison operators:

- ==;
- !=;
- >;
- >=;
- <;
- <=;
- exists;
- empty;
- truthy.

Logical composition:

- AND;
- OR;
- NOT.

Complex decision logic should be implemented by a MOD rather than by growing a large expression language inside the Core.

## 7. Loop

Loops are required for iterative workflows, including agent-like flows.

A loop should require a finite guard such as `max_iterations`.

Example:

```json
{
  "type": "loop",
  "until": {
    "value": "$state.finished",
    "op": "==",
    "compare": true
  },
  "max_iterations": 20
}
```

Infinite loops are not part of the v1 design.

Long-running or persistent services should later be modeled separately instead of pretending to be infinite Flow loops.

## 8. State

Flow v1 has run-scoped state.

State exists only to coordinate one Flow execution.

Examples:

```text
state.retry_count
state.last_result
state.finished
```

Persistent memory is not a Core responsibility and should be provided by a MOD.

## 9. Execution state

A Node invocation should have a small shared lifecycle:

- pending;
- running;
- succeeded;
- failed;
- cancelled;
- timed_out.

## 10. Progress and events

A running MOD may emit execution events such as:

- progress;
- metric;
- log;
- preview / informational events.

Example:

```json
{
  "type": "progress",
  "current": 18,
  "total": 30
}
```

In v1, events are execution telemetry and are not normal Flow data edges.

Formal node outputs are delivered through the final result.

Streaming data flows may be added in a later specification.

## 11. Errors

A failed MOD call returns a structured error.

Example:

```json
{
  "code": "OUT_OF_MEMORY",
  "message": "Not enough GPU memory",
  "details": {}
}
```

The Core transports the error without needing to understand MOD-specific error codes.

If a Flow defines an error route, execution follows it.

Otherwise, an unhandled node failure fails the Flow.

## 12. Retry

Retry belongs to Flow control.

Example:

```json
{
  "retry": {
    "max": 3,
    "delay_ms": 1000
  }
}
```

Domain-specific recovery logic belongs in a MOD or explicit Flow.

For example, automatically changing a training batch size after an out-of-memory error is not a generic Core behavior.

## 13. Timeout and cancellation

A Node may specify a timeout.

A running Flow may be cancelled.

The MOD protocol must provide a way for the Core to request cancellation of an active invocation.

## 14. Subflows

A Flow may expose inputs and outputs and be invoked from another Flow.

This allows reusable Flow components and prevents large workflows from becoming a single monolithic graph.

Example:

```text
CI Fixer
├─ Gather Context.flow
├─ Diagnose.flow
├─ Apply Fix.flow
└─ Verify.flow
```

## 15. What is intentionally not part of Flow v1

The initial version should avoid:

- realtime event-to-edge streaming;
- distributed Flow execution;
- remote workers;
- cron / scheduler behavior;
- persistent memory;
- transactions;
- a complex embedded expression language;
- unrestricted custom GUI rendering by MODs;
- dynamic self-rewriting Flow graphs;
- multi-agent-specific Core primitives.

These can be added later if real use cases require them.

## 16. Guiding boundary

**Core / Flow controls how work proceeds.**

**MODs perform the work.**

Examples:

```text
Dataset -> Training MOD -> Evaluation MOD -> Export MOD
```

and:

```text
Input -> LLM MOD -> Action -> Tool MOD -> Result -> Loop
```

are both ordinary Flows from the Core's point of view.


## 17. 実装状況（2026-12-05）

`core/internal/flow` に、次を実装した。

- 検査: 形式名、ノードのid・種類・必須欄、エッジの参照、分岐の端子（true・false・value）、同じ入力への複数エッジの禁止、endの数（1つ）、循環（データと after の両方）。
- 実行: start・end・mod・branch・loop。データのエッジと after（順序だけ）。分岐は選ばれた側だけを有効にし、反対側はスキップされる。比較演算子は `==` `!=` `>` `>=` `<` `<=` `exists` `empty` `truthy`。
- 制限時間（ノードごとの timeout_ms）と、全体の取消し。取消された時は未実行のノードを cancelled にする。
- 同時実行: 依存のないノード（互いに待つ関係が無く、準備の済んだもの）は、同じ回に集めて同時に実行する。結果の反映（状態の set・get、endの値、出るエッジ）は宣言の順に1つずつ行うため、共有の状態に同時にさわることはない。依存のあるノードは、前の結果が反映されてから動く。試験 `parallel_test.go`（2つのMODが同時に呼ばれることを、呼出しの揃い方で確かめる）。

### この単位で決めたこと（仕様の未定を埋めた）

- loop は、本体（`body`、入れ子のFlow）を `max_iterations` 回まで繰り返す。本体の入力は、loopの状態（最初は loop の入力）。本体の結果を状態へ上書きし、次の回へ渡す。
- 終了条件は `until: {"key": "項目名", "op": "比較演算子", "compare": 値}`。状態の項目をこの条件で比べ、満たせば終わる。仕様例の `$state.finished` 形式は、この単位では使わない。
- 上限まで終了条件を満たさなければ、loop は失敗する（無限ループは作らない）。上限は 1 以上 1000 以下。

- 状態（set・get）は、Flowの1回の実行ごとに新しく作る。set は `key` に入力の `value` を保存し、`value` を出力する。get は `key` の値を `value` として出力し、無ければ失敗する。実行の順は `after` で決める（順序を決めないと、get が先に動く場合がある）。loop の本体は別の実行なので、外側の状態を読めない（試験 `TestLoopBodyDoesNotSeeOuterState`）。

- modノードは、`mod`・`action` の組、または `capability`（能力名）のどちらかで対象を指定する。両方を書くと検査で拒否する。能力名は、Projectの束縛を通って提供者へ届く。
- 参照値（`{"$ref": "…"}`）は、Core が中身を解釈せずに運ぶ。実行中はそのまま渡り、endに届く（試験 `TestRefPassesThroughUnchanged`）。形の検査は、固定の入力と比較値に対して行う。`$ref` を含むオブジェクトは、`$ref` だけを持ち、値が空でない文字列でなければならない。

### 再試行（retry）の決定

- mod ノードにだけ `retry: {"max": n, "delay_ms": m}` を付けられる。失敗したら、最大 n 回まで再試行する（初回を含めて最大 n+1 回呼ぶ）。
- 回数は 1 以上 10 以下、待ち時間は 0 以上 60000 以下（ミリ秒）。範囲外・mod 以外への付与は検査で拒否する。
- `timeout_ms` は試行ごとに区切る。再試行の待ちの途中で全体が取り消されたら、待たずに止まり、取消しとして記録する。
- 取消しは再試行しない。制限時間の超過は再試行する。
- 全て失敗したら、回数を含む誤りを返す（例: `3 回試行しましたが失敗しました`）。

### エラー経路（error）の決定

- mod・loop・call ノードは、失敗したら `error` の出力を持てる（`"from": "m.error"`）。流し先のエッジがあれば、失敗は Flow を止めず、そのエッジへ `{"code": 状態, "message": 内容}` を渡す。他の出力は無効になり、後段はスキップされる。
- 流し先が無い失敗は、従来どおり Flow を失敗させる。
- 取消しは経路に乗せない（全体の取消しなので、必ず止まる）。制限時間の超過と失敗は経路に乗る。
- `error` の出力は、失敗しうるノード（mod・loop・call）以外に付けると検査で拒否する。

### サブフロー（call）の決定

- `call` ノードは、インラインの `body`（Flow）を、ノードの入力を入力として1回実行し、その出力を自分の出力にする。
- 本体の中の mod は、呼び出し元と同じ呼出し口（Core）を使う。権限・束縛は呼び出し元と同じ。
- `body`（インライン）か `flow`（Project の中の相対パスのファイル）のどちらか一方を書く。両方・どちらも無いは検査で拒否する。
- `flow` は Project を開いて入口を読む時に解決し、本体として差し込む。Project の外を指す参照と、循環する参照は拒否する。
- `body` は検査の対象で、本体の検査に通らなければ Flow の検査で拒否する。

### 論理演算（and・or・not）の決定

- `and`・`or` は入力 `a` と `b`、`not` は入力 `a` を持つ。出力は `value`（真偽値）。
- 入力は、エッジか固定の `inputs` のどちらかで必ず与える（無ければ検査で拒否）。名前が違う入力も拒否する。
- 真偽の判定は、分岐と同じ規則（空・0・nullは偽、それ以外は真）。

同時実行の上限: `RunWith` と `oll run --max-parallel N` で、同時に動くノードの数を N 以下にできる（0 は無制限。既定は無制限）。試験 `TestMaxParallelLimitsConcurrency`。
