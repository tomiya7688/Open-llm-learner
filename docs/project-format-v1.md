# Project Format v1

> 目的: Projectをディレクトリとして保存する形式と project.json の役割を定める。
> 状態: 基準仕様（baseline）
> 最終確認日: 2026-12-04

Status: **baseline specification**

A project is a directory. `project.json` is the entry point and canonical saved state.

## Directory convention

```text
my-project/
├─ project.json
├─ flows/
│  └─ *.flow.json
├─ tasks/
│  └─ *.task.json
├─ runs/
│  └─ <実行の識別子>.json
├─ saves/
│  └─ <タスクの識別子>.json
├─ dataset-contracts/
│  └─ *.dataset-contract.json
├─ recipes/
│  └─ *.recipe.json
├─ mappings/
│  └─ *.dataset-map.json
├─ configs/
│  └─ *.config.json
├─ refs/
│  └─ *.ref.json
├─ schemas/
│  └─ *.schema.json
├─ scripts/
│  └─ ...
└─ packages/
   └─ ...
```

Document types are separated by folder and filename suffix.

YAML is not used.

## project.json

Example:

```json
{
  "format":"open-llm-learner.project",
  "format_version":1,
  "id":"example-project",
  "name":"Example Project",

  "entrypoints":{
    "default":"flows/main.flow.json",
    "train":"flows/train.flow.json"
  },

  "mods":[
    {
      "id":"official.file",
      "version":"0.1.0",
      "digest":"sha256:optional-package-digest",
      "permissions":[
        "host.filesystem.read"
      ]
    }
  ],

  "capabilities":{
    "filesystem.read_text":{
      "mod":"official.file",
      "action":"read_text"
    }
  },

  "configs":{
    "training":"configs/training.config.json"
  },

  "refs":{
    "base_model":"refs/base-model.ref.json",
    "dataset":"refs/dataset.ref.json"
  },

  "schemas":{},
  "metadata":{}
}
```

## Reproducibility rule

The project directory is the source of reproducible project state.

Anything required to reconstruct the intended project behavior should be represented directly or by stable reference in the project:

- Flow files;
- selected MOD ids and versions;
- granted permissions;
- capability bindings;
- configurations;
- model/dataset/artifact references;
- scripts;
- seeds and deterministic settings where relevant.

A separate reproducibility database is not required.

## Capability binding

Flows and MODs may ask for a semantic capability rather than a fixed implementation.

The project resolves the capability:

```json
{
  "capabilities":{
    "filesystem.read_text":{
      "mod":"official.file",
      "action":"read_text"
    }
  }
}
```

This allows an official provider to be replaced by a community/private provider without changing the Flow.

## References

Large resources are stored as references rather than embedded in project JSON.

A `.ref.json` document should minimally identify a URI/path and may include integrity metadata:

```json
{
  "format":"open-llm-learner.ref",
  "format_version":1,
  "uri":"file:///models/example",
  "digest":"sha256:optional",
  "metadata":{}
}
```

The Core treats the referenced resource as opaque.

## Portability

Relative project paths are preferred when practical.

External absolute paths and remote URIs are allowed, but naturally reduce portability.


## Resource policy

A project may reference a resource policy in a config document.

Example:

```json
{
  "resources": {
    "ram": {
      "mode": "auto",
      "max_fraction": 0.90,
      "min_free_bytes": null
    },
    "vram": {
      "mode": "auto",
      "max_fraction": 0.90,
      "min_free_bytes": null
    },
    "disk_cache": {
      "max_bytes": null
    },
    "heavy_task_concurrency": 1
  }
}
```

The numeric values above are examples, not fixed defaults.

Auto mode must preserve RAM/VRAM headroom and must not target 100% usage.

Runtime/Training MODs may receive these constraints and respond with a lower-memory plan.


## Model creation documents

Task-first Model Builder projects may store the following documents:

- `tasks/*.task.json` — semantic model task definition;
- `dataset-contracts/*.dataset-contract.json` — training example input/target contract;
- `recipes/*.recipe.json` — compatible model architecture/objective/training recipe;
- `mappings/*.dataset-map.json` — mapping from physical dataset fields into a Dataset Contract.

These documents are optional for Projects that only consume existing models.

They are normal project documents and may be provided by official, community, or user-defined model-building workflows.

Suggested schema files:

- `schemas/task.schema.json`;
- `schemas/dataset-contract.schema.json`;
- `schemas/model-recipe.schema.json`.

The Core should transport/reference these documents but does not need to understand architecture-specific fields inside a Model Recipe.

## 実行記録（runs/）

`oll run` は、Flowの実行のたびに、`runs/<実行の識別子>.json` を1件作る（成功・失敗・期限切れ・取消しのいずれでも残す。Flowを読み込む前の失敗は作らない）。Task State の土台になる。

```json
{
  "format": "open-llm-learner.run",
  "format_version": 1,
  "id": "20261205-010203.000",
  "kind": "flow",
  "entry": "default",
  "status": "failed",
  "error": "ノード \"g\" が失敗しました: ...",
  "started_at": "2026-12-05T01:02:03Z",
  "finished_at": "2026-12-05T01:02:04Z",
  "nodes": {"start": "succeeded", "g": "failed", "end": "skipped"},
  "node_times": {
    "start": {"Started": "2026-12-05T01:02:03Z", "Finished": "2026-12-05T01:02:03Z"},
    "g": {"Started": "2026-12-05T01:02:03Z", "Finished": "2026-12-05T01:02:03Z"}
  },
  "node_errors": {"g": "状態 \"missing\" がありません"},
  "output": {}
}
```

- `kind` は実行の種類。`flow`（`oll run`・タスクの段階）または `bench`（`oll bench`）。空の記録は flow として扱う。タスクの段階の記録は、`task`（タスクの識別子）と `stage`（段階の名前）を持つ。
- `status` は `succeeded`・`failed`・`timed_out`・`cancelled` のいずれか（Flowの実行状態と同じ語）。
- ベンチマーク（`kind: bench`）では、`entry` に定義の id を入れ、`nodes` に問題ごとの合否（succeeded・failed）、`node_errors` に不合格の理由、`node_events` に問題ごとのイベントを入れる。`output` には能力名・合計・合格数・結果ファイルの場所を入れる。不合格があっても、実行そのものは `succeeded` になる（合否は `output.passed` で見る）。
- `nodes` は、ノードごとの状態。`node_events` は modノードが送ったイベント（届いた順。`name`・`data`（MODの内容をそのまま）・`at`）。1ノードあたり200件まで。超えた分は `events_dropped`（ノードごとの件数）に数える。`node_times` は実行したノードの開始・終了時刻（UTC。スキップしたノードは含まない）。`node_errors` は失敗したノードのエラー内容（error の経路へ流した失敗を含む）。`output` は end の値（失敗時は空）。
- 識別子は開始時刻（UTC、ミリ秒まで）から作り、ファイル名に使えない文字は `_` に置き換える。同じ名前のファイルは上書きせず、失敗として返す。
- 記録を残せなかった時は、Flowが成功していても失敗として返す（結果が残らないまま成功と言わないため）。
- 一覧と表示: `oll runs <projectフォルダ>` は識別子・種類・状態・入口・タスク・段階・開始時刻の表を出す（タスクと段階は無い記録では「-」）（記録が無ければ「記録はありません」）。`oll runs <projectフォルダ> <識別子>` は1件の記録をJSONで出す。

## 実装状況（2026-12-05）

- `core/internal/project` で実装済み: `Create`（フォルダと project.json を作る）、`Open`（format と format_version を確かめ、参照先のファイルが無ければ ErrInvalid）、`Save`（一時ファイルへ書いてから置き換える）、`LoadFlow`（入口のFlowを読む）、`Bind`（能力の束縛を host へ渡す）。
- MODの探索（`Discover`・`ModRoots`）: project の `packages/mods/` を最初に、次に利用者の置き場、最後に公式の `mods/` を見る。同じidは先に見つかったものを採る。
- 実行（`oll run`）: `oll run [--entry 名前] [--input JSON] [--user-mods DIR] [--official-mods DIR] [--max-parallel N] <projectフォルダ>`（`--max-parallel` は同時に動くノードの上限。0 は無制限） で、Projectを開き、MODを探して登録し、能力を束縛し、project.json の権限を付与してから入口のFlowを実行する。結果（endの値）をJSONで出力する。
- Flowのmodノードは、`mod`・`action` の代わりに `capability` で能力名を指定できる（束縛された提供者へ届く）。
- 能力の束縛に `defaults`（既定の入力）を書ける。呼出の入力はその上に重ねられ、呼出の入力が優先する。入力の null は既定値を消さない。例: `"llm.chat": {"mod":"official.llm","action":"chat","defaults":{"endpoint":"http://127.0.0.1:8081","max_tokens":2048}}`。
- 実行記録（`project.SaveRun`）: 上の「実行記録」の形式で `runs/` に書く。同じ時刻から作られた識別子は `-2`・`-3` と番号を付けて避ける。一覧は `oll runs --task ID --stage 名前 <projectフォルダ>` で絞れ、`--limit N` を付けると新しい順に N 件だけ出る（MCP の `oll_runs` も `task`・`stage`・`limit` で絞る）。試験は `runs_test.go`・`cli/run_test.go`・`cli/runs_filter_test.go`（成功・失敗の両方、絞り込み）。
- タスク（`tasks/<id>.task.json`、形式 `open-llm-learner.task` 版 `1`）: 段階（id と入口の名前）の並びを宣言の順に実行する。`oll task run [--input JSON | --resume] <projectフォルダ> <タスクid>`、`oll task status`、`oll task reset`（保存を `saves/history/` へ移す。定義を変えた後は reset してから新しく実行する。前の保存と実行記録は残る）、`oll task history`（移した前の保存を新しい順に）、`oll task list`（定義の一覧と保存の進み）、`oll task plan`（実行せずに、同時に動く段階の波を表示）。`oll check` は入口に加えてタスクの定義も検査する（誤りは名前を付けて表示）。段階定義の `retry`（0〜5）は、失敗後に同じ入口を実行し直す回数。 段階定義の `use`（前の段階の id の配列）は、その段階が受け取る出力を選ぶ。無ければ成功済みの全段階を渡す。保存（`saves/<id>.json`、形式 `open-llm-learner.save` 版 `1`）は段階ごとに書き換え、失敗した段階で止まる。`--resume` で成功済みの段階を飛ばして続きを実行する。試験は `project/stage_test.go` と `cli/task_test.go`。設計は [段階実行](stage-run-v1-draft.md)。
- 権限の付与（`ApplyGrants`）: `mods[].permissions` を権限の方針へ付与する。MODの宣言していない権限は拒否し、1つでも誤りなら何も付与しない。
- digest の照合は実装済み（`ApplyGrants` で、宣言と実際のパッケージが違えば拒否。値は `oll mod-digest` で表示。計算規則は mod-package-v1 の「パッケージの要約（digest）」）。
- 未実装: `mod://` の起動。
- 試験 `core/internal/demo/project_demo_test.go`: Projectフォルダの中の `packages/mods` と入口のFlowだけで、多段のFlowが権限の付与後に動くことを確かめる。
