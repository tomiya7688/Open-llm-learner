# Dataset Pipeline

> 目的: DatasetをTraining前にSource・Import・検査などの段階で処理する流れを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. DatasetはTraining前にPipelineを持つ

DatasetをそのままTraining MODへ渡すだけではありません。

```text
Source
 -> Import
 -> Normalize
 -> Map to Dataset Contract
 -> Validate
 -> Split
 -> Optional Transform/Augment
 -> Cache
 -> Train
```

各段階はMODで差し替え可能です。

## 2. Source

Source例:

- JSONL;
- CSV;
- text files;
- source code tree;
- database export;
- chat logs;
- synthetic data;
- model-generated labels;
- game help database.

Coreは物理形式を理解しません。

## 3. Mapping

Physical dataset columns/fieldsをDataset ContractへMappingします。

例:

```json
{
  "map": {
    "before_code": "inputs.source",
    "instruction_text": "inputs.instruction",
    "after_code": "targets.result"
  }
}
```

## 4. Normalize

Normalize例:

- encoding;
- newline;
- whitespace;
- text cleanup;
- code normalization;
- label normalization;
- duplicate removal;
- invalid sample filtering.

Normalize処理はTask-specificでも構いません。

## 5. Split

train / validation / testは明示的に扱います。

Split方法:

- random;
- stratified;
- group-aware;
- time-aware;
- project/repository-aware;
- user-provided.

Code Taskでは同一Repository由来Sampleがtrain/testへ跨がないようにするなど、Leakage対策をRecipeが推奨できます。

## 6. Synthetic Data

Teacher ModelやRuleからDatasetを生成できます。

例:

```text
Function Presets
 -> Mutation Generator
 -> Instruction Generator
 -> Target Edit
 -> Validation
 -> Dataset
```

生成元をmetadataへ残します。

## 7. Human Correction

Model生成Labelを人が修正した場合:

- original label;
- corrected label;
- source;
- reviewer metadata;

を保持できます。

## 8. Dataset Artifact

Processed DatasetはArtifactとしてCacheできます。

Source Datasetを破壊しません。

```text
raw source
 -> processed artifact
 -> tokenized/cache artifact
```

## 9. Reproducibility

Projectは:

- source reference;
- mapping;
- transforms;
- split seed/policy;
- generated artifact digest;

を保存します。

## 10. Streaming Dataset

巨大Datasetでは全件をMemoryへ読み込まない。

Dataset MODは:

- streaming read;
- chunking;
- shuffle buffer;
- sample index;

を提供可能です。

## 評価表の不正行の拒否（U254）

照合の表の行は、ラベルが空でない文字列で、passed と total は整数（真偽値と小数を除く）で、0 ≤ passed ≤ total・total ≥ 1 でなければ拒否します。ラベルの欠落は、KeyError ではなく入力の誤り（ValueError）にしました。試験は `MatchTableRowTest`（`test_evaltable_edges.py`）です。


## Markdown とコードの入力（U265）

- 実装: `core/cmd/mods/train/textinput.py`。学習データのフォルダ（`trainer.read_dataset_bytes`）は、`.txt`・`.md`・`.markdown`・主なコード（`.py`・`.go`・`.js`・`.ts`・`.c`・`.h`・`.java`・`.rs`・`.sh`・`.rb`・`.sql`）を相対パスの順に連結します。画像などその他の拡張子は含めません。
- 揃え方: `.txt` は中身を変えません（既存の成果物の大きさと一致させるため）。Markdown と コードは、BOM を取り、CRLF を LF にします。Markdown のコードブロックの中は、行末の空白も含めてそのまま残します。コードは行末の空白だけを取り、字下げは変えません。
- 拒否: UTF-8 でないファイルは入力の誤りとして拒否します。学習に使えるファイルが一つも無いフォルダも拒否します。
- 制限: データセットの共通読込み（`datasets.py`）は、まだ `.txt` だけを扱います。学習データのフォルダと揃えるのは、データセット契約の改訂と同時に行います。
