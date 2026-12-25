# エージェントのタスク状態と予算（Issue #71）

> 状態: 実装済み（純粋な状態機械のみ）

## 要約

エージェント作業（Task）の状態を、標準ライブラリだけで動く純粋な状態機械として実装しました。作業は `created`・`running`・`paused`・`done`・`failed`・`over_budget` のいずれかの状態を持ちます。ステップごとのコストを使用量に加算し、予算を超えると `over_budget` で止まります。一時停止と再開、終了も扱います。

この段階では実プロセスを起動せず、エージェントの実行・ツール呼び出し・モデル呼び出しは行いません。予算の値は数値のデータとして受け取るだけです。すべての関数は入力を変更せず、新しい dict を返します。

## 目的

長時間の自律実行を安全に管理するため、作業の状態と予算を明確な規則で表します。予算超過で確実に停止し、一時停止しても作業の状態を失わないことを、試験で確かめられる形にします。

## 対象（Issue #71）

Issue #71 の「Task State」「Budget」「Control」のうち、この段階で扱うのは次の範囲です。

- Task State: 名前・予算・使用量・状態・遷移の履歴を持つ作業 dict。
- Budget: 予算ステップ数（`budget_steps`）と使用量（`used_steps`）。予算超過で `over_budget` にします。
- Control: 一時停止（pause）、再開（resume）、終了（finish）。

次の項目は、この段階の対象外です。

- 反復回数・ツール呼び出し回数・経過時間・トークン・リモート費用の予算。
- Host Resource Governor の資源予算の参照。
- 強制停止（force stop）・キャンセル（cancel）・ユーザー指示の注入（steer）・権限の昇格要求。
- 安全な永続化の境界（行動前・行動後・計画更新後・検証後）。
- Project/Run UI からの状態表示。

依存先の #70（Autonomous Agent Controller）・#11（timeout・cancel・retry）・#75（Emergency Stop）は、この段階では利用しません。

## 仕様

### データの形

作業は次のキーを持つ dict です。

| キー | 型 | 意味 |
| --- | --- | --- |
| `name` | 文字列 | 作業名。空文字は不可。 |
| `budget_steps` | 整数（0 以上） | 予算ステップ数。 |
| `used_steps` | 整数（0 以上） | 使用したステップ数の合計。 |
| `state` | 文字列 | 現在の状態。 |
| `history` | リスト | `(遷移元, 遷移先)` の組の列。関数が呼ばれた順に並びます。 |

### 状態遷移の表

| 現在の状態 | 操作 | 次の状態 | 条件 |
| --- | --- | --- | --- |
| `created` | `start` | `running` | なし |
| `running` | `step(cost)`（使用量 ≤ 予算） | `running` | 使用量が予算ちょうどでも停止しない |
| `running` | `step(cost)`（使用量 > 予算） | `over_budget` | 使用量を加算した後に判定する |
| `running` | `pause` | `paused` | なし |
| `paused` | `resume` | `running` | なし |
| `over_budget` | `resume` | `over_budget` | 状態は変えない。履歴に同じ状態の記録を残す |
| `running` | `finish(True)` | `done` | なし |
| `running` | `finish(False)` | `failed` | なし |
| `paused` | `finish(True)` | `done` | なし |
| `paused` | `finish(False)` | `failed` | なし |

上の表にない組み合わせは `ValueError` になります。例として、`created` の作業に `step` や `pause` を行うこと、`paused` の作業に `step` を行うこと、`over_budget` の作業を `finish` すること、`done` や `failed` を再開することは、いずれもエラーです。

### 状態の意味

| 状態 | 意味 |
| --- | --- |
| `created` | 作られたが、まだ実行を始めていない。 |
| `running` | 実行中。ステップを加えられる。 |
| `paused` | 一時停止中。使用量と履歴は保たれ、再開できる。 |
| `done` | 成功で終了した。以降の操作は受け付けない。 |
| `failed` | 失敗で終了した。以降の操作は受け付けない。 |
| `over_budget` | 予算を超えた。再開しても実行に戻らない。 |

終了した作業（`done`・`failed`）は、どの操作も受け付けません。予算超過の作業は、再開しても実行に戻らない点が `paused` と異なります。

### 履歴の読み方

履歴は、操作が成功するたびに1件追加されます。`step` は、予算内であれば `("running", "running")` を、予算を超えた時は `("running", "over_budget")` を記録します。`resume` の `over_budget` は、状態が変わらないことを `("over_budget", "over_budget")` で残します。これにより、どの操作がどの順で行われたかを後から追えます。

### 関数

- `new_task(name, budget_steps)`: 初期状態 `created` の作業を作ります。
- `start(task)`: `created` を `running` にします。
- `step(task, cost)`: 実行中の作業の使用量に `cost` を加えます。予算を超えると `over_budget` にします。
- `pause(task)`: 実行中の作業を `paused` にします。
- `resume(task)`: `paused` を `running` に戻します。`over_budget` は超過のまま保ちます。
- `finish(task, ok)`: 実行中または一時停止中の作業を `done` または `failed` にします。

### 入力の検査

- 整数の引数（`budget_steps`・`cost`）は `bool` を含めて `int` のみ許可し、0 未満は拒否します。`bool` は整数として扱いません。
- `name` は空でない文字列のみ許可します。
- `ok` は `bool` のみ許可します。
- 作業 dict は `dict` であり、必須キーと既知の状態を持つ必要があります。違反は `ValueError` になり、エラーの文言は日本語です。

### 不変性

すべての関数は元の dict と履歴リストを変更しません。新しい dict を作り、履歴のコピーに遷移を1件追加します。

### 補助操作（assist_ops_issue_ah）

`OPS = {"utility_task_apply": run_task_apply}` を登録します。`run_task_apply(params)` は `{"task": 作業 dict, "events": [イベント dict, ...]}` を受け取り、イベントを先頭から順に適用して `{"task": 最終の作業 dict}` を返します。

- イベントの `op` は `start`・`step`・`pause`・`resume`・`finish` のいずれかです。`step` には `cost`、`finish` には `ok` が必要です。
- `created` の作業は、最初のイベントの前に自動で `start` します。
- `params` が dict でなければ `TypeError`、キーの欠落や不正なイベントは `ValueError` になります。

## 試験

試験は標準ライブラリの `unittest` を使います。実行は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_agent_task_state test_assist_ops_issue_ah -q
```

- `test_agent_task_state.py`: 初期化、各遷移、予算ちょうどと超過の境界、`bool` と負の値の拒否、入力 dict の不変性、履歴の記録、必須キーと未知の状態の検査。29件。
- `test_assist_ops_issue_ah.py`: `OPS` の登録、イベント列の順次適用、`created` の自動開始、予算超過の停止、`TypeError` と `ValueError` の発生。9件。

文法の検査は `python3 -m py_compile` で行います。また、各関数の直前にある日本語の JSON 風コメントは、1行ずつ JSON として読めることを確かめています。

## 未対応

- 実エージェントの実行はありません。作業の `step` は、呼び出し元が渡したコストを数えるだけです。
- ツール呼び出し（capability call）は扱いません。
- 予算の値は数値のデータとして受け取ります。資源の予算や費用の計算は、この段階では行いません。
- 反復回数・経過時間・トークン・リモート費用の予算は未対応です。
- 強制停止・キャンセル・ユーザー指示の注入・権限の昇格要求は未対応です。
- 安全な永続化の境界と、停止後の再開（Emergency Stop 後の再開）は未対応です。
- Project/Run UI への状態表示は未対応です。
