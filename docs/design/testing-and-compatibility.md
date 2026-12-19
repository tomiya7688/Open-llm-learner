# Testing / Compatibility設計

> 目的: Architecture capability・公式テスト済みの経路・コミュニティ対応などの保証範囲を分けて定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. 何を保証するかを分ける

Open LLM Learnerは:

- Architecture capability;
- Officially tested path;
- Community-supported path;

を区別します。

## 2. Test Matrix

最低限の軸:

- Task;
- Recipe;
- Training Method;
- Artifact Format;
- Runtime;
- Export Target;
- OS;
- accelerator;
- memory mode.

全組み合わせを公式QAする必要はありません。

## 3. Reference Paths

v1.0では少なくとも:

### Specialized Task Model
Task -> Dataset -> Recipe -> Train -> Evaluate -> Runtime -> Export

### LLM
Dataset -> LLM Recipe -> FT/LoRA -> Evaluate -> Runtime -> Export

### Agent
Model(s) -> Capability -> Tool loop -> Verify -> Final

をReference E2Eとして固定します。

## 4. Golden Tests

小型Task ModelはDeterministic Testを作りやすい。

例:

- classification labels;
- structured edits;
- extraction fields;
- rank order.

これらをRelease Regressionへ使います。

## 5. Runtime Export Tests

Exporterごとに:

- generated files;
- target application load;
- basic inference;
- metadata;
- version compatibility;

を確認します。

## 6. Model Artifact Round-trip

可能な形式では:

```text
Import
 -> Canonical
 -> Export
 -> Re-import
 -> inference/evaluation
```

を確認します。

## 7. Resource Tests

- Stop;
- Force Stop;
- memory headroom;
- streaming fallback;
- checkpoint/resume;
- low priority preemption;

もProduct QA対象です。

## 8. Unsupported

未検証構成は:

- Unsupported;
- Experimental;
- Community;

をUI/Docsへ表示します。

「設計上可能」と「公式保証済み」を混同しません。

## 9. Node と Python の試験を一括で回す（W47・X77）

`tools/gui` の Node 試験（`test_*.js` と `*.test.js`、直下のファイル）と、Python 試験（`tools/gui` と `core/cmd/mods/train` の直下の `test_*.py`）を一つのコマンドで回し、件数と失敗の件数を出します。

```bash
bash tools/gui/run_all.sh
```

- Node は各ファイルを `node --test` で、Python は各ファイルを `python3 -m unittest` で、一つずつ順に動かします（Playwright の Chromium を同時に多く起動しないため）。Python は各ファイルのフォルダを作業場所にして動かし、同じフォルダの部品を import できるようにします。
- 1 ファイルの上限は、Node が既定 240 秒（`PER_FILE_TIMEOUT`）、Python が既定 120 秒（`PY_PER_FILE_TIMEOUT`）です。例: `PY_PER_FILE_TIMEOUT=60 bash tools/gui/run_all.sh`。上限を超えたファイルは終了コード 124 の失敗として、1 件に数えます。
- Python の件数は unittest の `Ran N tests` と、最後の `OK` または `FAILED (failures=…, errors=…)` の行から読みます。読めない失敗（タイムアウトや読み込みの失敗）は 1 件として数えます。飛ばした試験は失敗に数えず、飛ばし件数として別に出します。
- 結果は Node と Python を分けて「試験ファイル数・失敗したファイル数・成功と失敗の件数」を出し、合計も出します。失敗したファイル名の一覧と、詳細ログの一時ディレクトリのパスも出ます。全て成功した時は終了コード 0、失敗が一つでもあれば 1 です。
- Python の試験は `core/cmd/mods/train` だけで約 2200 ファイルあり、1 ファイルが約 1 秒かかるため、全件は数十分かかります（実測の全件の時間は未計測）。全件を一度に回す時は、時間を気にせず別の端末や背景で実行してください。`.pyc` は書かない（`PYTHONDONTWRITEBYTECODE=1`）ので、リポジトリは汚れません。
- Playwright を使う `browser_*_flow.js` は、この一括の対象外です（別に回します）。
