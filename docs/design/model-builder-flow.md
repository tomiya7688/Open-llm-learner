# Model Builder Flow

> 目的: Model Builderが標準Flowを生成し、Project内の普通のFlow/Configへ落とす流れを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. Model Builderは標準Flowを生成する

利用者はGUI Wizardを使ってもShellを使っても、最終的にはProject内の普通のFlow/Configへ落ちます。

## 2. Creation Flow

```text
Select Task
 -> Resolve Dataset Contract
 -> Map Dataset
 -> Dataset Preflight
 -> Recommend Recipe
 -> Resolve Config
 -> Resource Preflight
 -> Train
 -> Evaluate
 -> Promote Candidate
 -> Test Runtime
 -> Export
```

## 3. Task Selection

Task definitionを選択します。

Custom Taskも可能。

## 4. Dataset Mapping

Physical DatasetをContractへMapping。

Invalid sample数等を表示します。

## 5. Recipe Recommendation

対応Recipeを:

- quality expectation;
- memory;
- latency;
- training cost;
- target runtime;

と共に比較します。

## 6. Training

Training MODはprogress eventを返します。

Model Builderは:

- loss;
- metric;
- step;
- RAM/VRAM;
- checkpoint;

を表示できます。

## 7. Evaluation

Task-specific Evaluatorを実行。

Threshold未達なら:

- keep candidate;
- revise training;
- try another Recipe;
- manual promote;

を選択可能。

## 8. Promotion

CandidateをCanonical ArtifactへPromotion。

自動/手動。

## 9. Runtime Test

選択Runtimeで実際にload/inference。

Training successだけで終わらない。

## 10. Export

Weight / Runtime / Package。

## 11. Resume

途中でProjectを閉じても:

- mapped dataset;
- resolved config;
- checkpoints;
- candidate artifact;
- evaluation;

から再開できるようにします。

## 12. Shell

Shellも同じFlowを段階実行できます。

例概念:

```text
ollm model task ...
ollm model dataset ...
ollm model recipe ...
ollm model preflight
ollm model train
ollm model evaluate
ollm model promote
ollm export ...
```

Command名はCLI実装時に確定します。

## 実装状況（GUI の Task 選択）

学習画面（`gui/learn/`）に「Task を選んで学習」の欄を追加しました。文章の判断（judgment_train）、規則・検索（bm25_build・ranker_train）、翻訳・校正・補足（seq2seq_train）、画像説明（img2txt_train）、画像生成（txt2img_train。入力の形が違うことを画面に表示）を選べ、Task ごとの入力欄に切り替わります。結果は成果物の場所と指標を表示し、失敗は既存の対処文（hint）の欄に出します。実装は `gui/learn/tasks.js`、試験は `tools/gui/test_learn_tasks.js` です。Task 定義（name・input_kind・output_kind）、Dataset Mapping（列の対応の付け替えと Contract の検査）、種類の一致によるプリセット推薦は `core/cmd/mods/train/task_mapping.py`（validate_task・map_dataset・recommend_presets）に実装しました。未知の種類や必須項目の欠落は拒否し、自由記述からの自動生成は行いません。GUI の欄とこの推薦との接続は未実装で、この欄は既存の op を直接呼びます。
