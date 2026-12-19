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

## 9. GUI の Node 試験を一括で回す（W47）

`tools/gui` の Node 試験（`test_*.js` と `*.test.js`、直下のファイル）を一つのコマンドで回し、失敗の件数を出します。

```bash
bash tools/gui/run_all.sh
```

- 各ファイルを `node --test` で一つずつ順に動かします（Playwright の Chromium を同時に多く起動しないため）。
- 1 ファイルの上限は既定 240 秒で、`PER_FILE_TIMEOUT=60 bash tools/gui/run_all.sh` のように変えられます。上限を超えたファイルは失敗（終了コード 124）として 1 件に数えます。
- 結果は「試験ファイル数・失敗したファイル数・成功した試験の件数・失敗した試験の件数」と、失敗したファイル名の一覧で出ます。失敗したファイルの詳細ログは一時ディレクトリに残り、そのパスを表示します。全て成功した時は終了コード 0、失敗が一つでもあれば 1 です。
- 全件は約 100 秒（67 ファイル、481 件）です。長い時は `timeout 300 bash tools/gui/run_all.sh` のように上限を付けます。
- Python の試験（`test_learn_eval_display.py` など）と、Playwright を使う `browser_*_flow.js` は対象外です。
