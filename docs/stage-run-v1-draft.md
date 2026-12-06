# Stage Run v1 Draft

> 目的: 複数の段階（ステージ）を順に実行し、各段階の結果を保存して、途中から再開できる仕組みの形式と動きを定める。
> 状態: ドラフト（実装済み部分を含む）
> 最終確認日: 2026-12-05

## 要約

タスク（`tasks/<id>.task.json`）は、入口（entrypoint）の並びとして段階を書きます。`oll task run` は段階を順に実行し、段階ごとに結果を `saves/<タスクid>.json` へ保存します。失敗した段階で止まり、`--resume` を付けると、成功済みの段階を飛ばして続きから実行します。各段階の実行は、通常の実行記録（`runs/`）にも残ります。

## 1. 位置づけ

- Flow（1つの入口）の実行は `oll run`。段階の並びと保存はこの文書の範囲です。
- 段階は Flow の入口を1つずつ呼ぶだけで、段階の中身（ノード）は Flow v1 のまま変えません。
- 保存は Task State の土台です。実行記録（`runs/`）が「1回の実行の記録」なのに対し、保存は「タスク全体の進み具合」を表します。

## 2. タスクの形式

```json
{
  "format": "open-llm-learner.task",
  "format_version": "1",
  "id": "summarize-then-check",
  "name": "要約して検査する",
  "stages": [
    { "id": "summarize", "entry": "summarize" },
    { "id": "check", "entry": "check" }
  ]
}
```

- `id`: タスクの識別子（ファイル名と保存名に使う。英数字・`-`・`_`・`.` のみ）。
- `stages`: 1つ以上。各段階は `id`（タスク内で一意）と `entry`（project.json の `entrypoints` にある名前）を持つ。
- 検査: 形式名と版、id の形、段階の id の重複、入口の存在。どれかに違反すれば読み込まない。

## 3. 段階へ渡す入力

段階の入力は、次の形のオブジェクトです。

```json
{
  "input": { "...": "タスクの実行で与えた入力（--input）" },
  "stages": { "summarize": "（前の段階の出力）" }
}
```

- `input` は、タスクの最初の実行で与えた入力です。再開しても変わりません。
- `stages` には、それまでに成功した段階の出力を、段階の id をキーにして入れます。
- 段階の出力は、その Flow の `end` の値（JSON のオブジェクト）です。
- 段階定義の `use`（前の段階の id の配列）を書くと、`stages` にはその段階の出力だけを入れます。`use` が無ければ、成功済みの全段階を入れます。`use` に、自分や後の段階の id は書けません（読込で拒否）。

## 4. 保存の形式（saves/）

```json
{
  "format": "open-llm-learner.save",
  "format_version": "1",
  "task": "summarize-then-check",
  "input": {},
  "updated_at": "2026-12-05T10:00:00Z",
  "stages": [
    { "id": "summarize", "entry": "summarize", "status": "succeeded", "run_id": "20261205-100000.000", "output": {}, "started_at": "...", "finished_at": "..." },
    { "id": "check", "entry": "check", "status": "failed", "run_id": "20261205-100001.000", "error": "..." }
  ]
}
```

- `status` は段階ごとに `pending`・`succeeded`・`failed`。まだ実行していない段階は `pending`。
- 保存は、段階が終わるたびに書く（一時ファイルを作って置き換える）。途中で止まっても、それまでの段階は残る。
- `reset` で消した保存は `saves/history/<id>-<時刻>.json` に移り、前の保存として残る（再度の実行は新しい保存から始まる）。

## 5. 実行の流れ

1. タスクを読み、検査する。
2. 保存があるか調べる。
   - 無く、`--resume` も無い: 新しく作る（全段階 pending）。
   - 有り、`--resume` も無い: 失敗（`保存があります。続きから実行するには --resume を付けてください`）。上書きしない。
   - 有り、`--resume` あり: 保存を読み、入力は保存のものを使う。`--input` を同時に指定すると失敗する。
   - 無く、`--resume` あり: 失敗（`続きから実行する保存がありません`）。
3. 実行できる段階を集める。`succeeded` の段階は飛ばす（再実行しない）。段階は次のとき実行できる。
   - `use` がある: `use` の段階が全て `succeeded`。
   - `use` が無い: その前の段階が全て `succeeded`（従来どおりの順次の意味）。
4. 集めた段階を、`--parallel N`（既定 1）の上限まで同時に実行する。入力は 3 の形。結果は段階ごとに実行記録に残す（`kind: flow`、`stage` と `task` を入れる）。
5. 段階が終わるたびに保存を書く。成功なら `succeeded` と出力、失敗なら `failed` と理由を保存する。失敗が出た後は、新しい段階を始めず止まる（同じ束の成功した段階は保存に残り、後の `--resume` で再実行しない）。
6. 実行できる段階が無くなったら終わり。全段階が成功していれば、最後の段階の出力を表示する。

## 6. 取消し・期限

- 全体の制限時間（`--timeout`、既定 30 分）は、タスク全体で1つ。段階の途中で切れた時は、その段階を `failed` にして保存する。
- 取消しは保存を壊さない。保存は段階の境界でだけ書く。
- 配送は「少なくとも1回」。試行の実行記録を書いてから保存を書くため、その間で止まると、保存には無い段階が次の再開で実行し直される。段階の入口に副作用がある場合は、この再実行を前提に作る。
- 実行記録を残せなかった試行は失敗として扱うが、再試行はしない（同じ入口を実行し直すと副作用が重なるため）。段階は `failed` になり、保存に理由が残る。
- 再試行の回数（`attempts`）は再開をまたいで累計する。

## 7. 利用方法

```text
oll task run    [--input JSON] [--resume] [--parallel N] [--user-mods DIR] [--official-mods DIR] [--timeout 30m] <projectフォルダ> <タスクid>
oll task reset  <projectフォルダ> <タスクid>
oll task status <projectフォルダ> <タスクid>
oll task restore <projectフォルダ> <タスクid> <履歴のファイル名>
```

- `restore` は、履歴の保存を現在の保存へ戻す（現在の保存は先に履歴へ移すので失わない。履歴のファイルは残す）。履歴の名前は `oll task history` で確かめる。MCP には出していない（保存を書き換えるため）。
- `status` は保存の内容を JSON で表示する（保存が無ければ「保存はありません」）。
- MCP: `oll_task`（`project`・`task`・`input`・`resume`・`parallel`）。結果は保存の内容（JSON）。`oll_task_list`（`project`）は定義の一覧と保存の進み、`oll_task_plan`（`project`・`task`）は実行せずに段階の波を返す。

## 8. 実装状況（2026-12-05）

- 実装済み（2026-12-06 追加分）: 段階の並列実行（`use` で依存を決め、`--parallel N` の上限まで同時に実行。`use` が無い段階は前の段階の成功を待つ）、段階の成功は1件ずつ保存する（並列でも書き込みは直列）、`reset` は保存を `saves/history/` へ移す（前の保存を残す）。
- 実装済み: タスクの読込と検査（`project.LoadTask`）、保存の読み書きと一覧（`LoadSave`・`WriteSave`・`ListSaves`）、段階の順次実行と段階ごとの保存（`cli.RunTask`）、`--resume` と組合せの検査、段階の実行記録（`task`・`stage` を持つ）、`oll task run|status|reset`（reset は保存を消す。実行記録は残す）、段階の入力の選択（段階定義の `use`。前の段階の出力だけを渡す）、段階の再試行（段階定義の `retry`、0〜5。失敗後に同じ入口を最大その回数まで実行し直す。試行ごとに実行記録を残し、保存の `attempts` に回数を書く。制限時間を過ぎたら再試行しない）、MCP の `oll_task`。
- 再開時の検査: 段階の id・入口・`use` のどれかが保存と違えば、`--resume` でも拒否する。既定の制限時間は、指定が 0 以下の時 30 分。
- 試験: `project/stage_test.go`（定義の検査・保存の往復と一覧）、`cli/task_test.go`（use を変えた後の再開の拒否、制限時間 0 の既定値）、`project/stage_delete_test.go`（保存の消去）、`cli/task_test.go` の再試行（常に失敗する段階が3回実行されて止まる、範囲外は拒否）、`cli/task_test.go`（reset の後に新しく実行できること）、`cli/task_test.go`（段階 second の失敗 → 直して `--resume` → 段階 first が再実行されないこと、組合せの拒否、保存の表示）。

## 9. 未実装（後の単位）

