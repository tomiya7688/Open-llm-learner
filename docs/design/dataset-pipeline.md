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

実装(U520): `core/cmd/mods/train/dataset_normalize.py`。NFC・改行LF・空白の統一、不正行(空・制御文字・長すぎ)の除外、初出順を保つ重複除去を行い、件数の内訳を返します。BOMとCRLFだけを扱う `textinput.normalize` は変えていません。

## 5. Split

train / validation / testは明示的に扱います。

Split方法:

- random;
- stratified;
- group-aware;
- time-aware;
- project/repository-aware;
- user-provided.

実装(U521): `core/cmd/mods/train/dataset_split.py`。random・stratified・group-awareをseed付きで生成し、`write_splits` の出力は既存の `split_check` にそのまま渡せます。time-aware は U549 で追加しました（下記）。project/repository 単位は U732 で追加しました（下記）。

実装(U549): `split_indices`・`make_split` の `method="time"` と `times`（行ごとの時刻。数値か ISO 8601 の文字列。タイムゾーン無しは UTC）。時刻の昇順で、前を train・中を validation・後ろを test にします。同じ時刻の行は同じ側に入ります。時刻が無い・壊れている・NaN・行数と合わない時は `ValueError` で止め、黙って捨てません。割合の指定は他の方式と同じです。JSON Lines からは `times_from_jsonl(lines, column="timestamp")` で列名を指定して取り出せます。試験は `test_dataset_split_time.py`（`test_order_by_time`・`test_same_time_same_side`・`test_iso_and_numeric_strings`・`test_broken_times_raise`・`test_missing_or_length_mismatch`・`test_jsonl_errors` ほか）です。

実装(U732): `split_indices`・`make_split` の `method="project"` と `method="repository"`。`groups` に行ごとの project または repository の値を渡し、同じ値の行は必ず同じ側（train・validation・test のどれか一つ）に入ります。切り方は group と同じで、seed で再現します。値が空文字・空白だけ・None・bool・文字列と整数以外の行は `ValueError`（行番号つき）で止め、黙って一つの塊にしません。JSON Lines からは `groups_from_jsonl(lines, column="project")` で列を取り出せます。試験は `test_dataset_split_group.py` です。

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

実装(U523): `core/cmd/mods/train/dataset_manifest.py`。`build_manifest` が入力ファイルごとの sha256・source 参照（ファイル名とサイズ）・mapping・split seed を一つの manifest にし、整列した digest から入力順に依らない全体 digest を作ります。`write_manifest` は原子的に保存し、`verify_manifest` は `{"ok", "mismatches"}` で再現を検査します。不正な入力は `ValueError` です。試験は `test_dataset_manifest.py` の `DatasetManifestTest`（`test_same_input_same_digest`、`test_order_independent`、`test_changed_content_detected`、`test_invalid_inputs`、`test_write_roundtrip` ほか）です。

実装(U558): 学習の前の検証です。`trainer.py` の `check_dataset_manifest` が、要求に `dataset_manifest`（manifest のパス）があれば `verify_manifest` を通し、不一致・manifest が見つからない・読めない時は日本語の `InputError` で、学習を始めずに止めます。検査するファイルは `dataset_files`（無ければ `dataset`）です。`dataset_manifest` が無い時の挙動は従来どおりで、止めません。`pipeline_run` の train 手順も同じ入口を通ります。試験は `test_dataset_manifest_gate.py` の `DatasetManifestGateTest`（`test_match_passes`、`test_mismatch_rejected_in_japanese`、`test_train_stops_before_learning_on_mismatch`、`test_pipeline_run_stops_on_mismatch`、`test_missing_manifest_file_rejected`、`test_not_specified_is_noop`、`test_broken_manifest_rejected`）です。

## 10. Streaming Dataset

巨大Datasetでは全件をMemoryへ読み込まない。

Dataset MODは:

- streaming read;
- chunking;
- shuffle buffer;
- sample index;

を提供可能です。

実装(U522): `core/cmd/mods/train/dataset_streaming.py`。行のstreaming、塊分け、shuffle buffer、行頭オフセットのsample indexを提供します。既存の `read_dataset_bytes` は変えず、大きい入力用の別経路です。

## 評価表の不正行の拒否（U254）

照合の表の行は、ラベルが空でない文字列で、passed と total は整数（真偽値と小数を除く）で、0 ≤ passed ≤ total・total ≥ 1 でなければ拒否します。ラベルの欠落は、KeyError ではなく入力の誤り（ValueError）にしました。試験は `MatchTableRowTest`（`test_evaltable_edges.py`）です。


## Markdown とコードの入力（U265）

- 実装: `core/cmd/mods/train/textinput.py`。学習データのフォルダ（`trainer.read_dataset_bytes`）は、`.txt`・`.md`・`.markdown`・主なコード（`.py`・`.go`・`.js`・`.ts`・`.c`・`.h`・`.java`・`.rs`・`.sh`・`.rb`・`.sql`）を相対パスの順に連結します。画像などその他の拡張子は含めません。
- 揃え方: `.txt` は中身を変えません（既存の成果物の大きさと一致させるため）。Markdown と コードは、BOM を取り、CRLF を LF にします。Markdown のコードブロックの中は、行末の空白も含めてそのまま残します。コードは行末の空白だけを取り、字下げは変えません。
- 拒否: UTF-8 でないファイルは入力の誤りとして拒否します。学習に使えるファイルが一つも無いフォルダも拒否します。
- 共通読込み（`datasets.py`）も同じ規則を使います（U282）。文字コードは UTF-8 だけです。

## Dataset MOD の操作（U360）

Dataset の読込みと検査は、`mods/official.dataset/mod.json` の 4 つの操作として宣言します。各操作の capability 名は `dataset.<操作名>` の形です。

| 操作 | capability | 役割 | 実装（関数） |
| --- | --- | --- | --- |
| open | `dataset.open` | フォルダや `.txt`・`.md`・コードを Dataset として読みます。 | `datasets.open_dataset` |
| preflight | `dataset.preflight` | 学習データのフォルダを、読む前に事前に検査します。 | `datasets.preflight_folder` |
| map | `dataset.map` | Dataset Contract に従って列を写像します。 | `dataset_map.dataset_map` |
| split_check | `dataset.split_check` | 学習と評価の分割の重なりを検査します。 | `split_check.split_check` |

- 宣言: `mods/official.dataset/mod.json` の `provides` に 4 操作を書きます。`permissions` は `host.filesystem.read` だけです。
- 配線: 各操作の関数が実在し、呼び出せることを試験で確かめます。試験は `test_dataset_mod_wiring.py` の `DatasetModWiringTest` です。宣言の形と実在は `test_dataset_mod_manifest.py` の `DatasetModManifestTest` でも確かめます。

## フォルダの事前検査（U351）

- 実装: `core/cmd/mods/train/preflight.py` は、入力がフォルダの時に `datasets.preflight_folder` を使います（U351）。存在・フォルダであること・学習に使えるファイルの有無を、読む前に確かめます。その後の中身の読込みは、学習と同じ連結（`datasets.open_dataset`）を使います。ファイルの入力は従来どおり、ファイルとして読みます。
- 受け付ける拡張子: `.txt`・`.md`・`.markdown`、およびコード系の `.py`・`.go`・`.js`・`.ts`・`.c`・`.h` など（`textinput.py` の規則と同じです）。それ以外の拡張子は、学習データに含めません。
- 拒否: 存在しないパス、フォルダでないパス、使えるファイルが一つも無いフォルダは、理由を付けて拒否します（`ValueError`）。
- 試験は `test_preflight_folder.py` の `PreflightFolderTest` です。使えるファイルのあるフォルダが通ること（`test_folder_with_usable_files_passes`）と、空のフォルダが拒否されること（`test_empty_folder_is_rejected`）を確かめます。

### 仕様と試験の対応

| 仕様 | 試験 |
| --- | --- |
| 4 操作の capability が `dataset.<操作名>` で、関数が callable である | `test_capability_names_follow_operation`、`test_each_capability_maps_to_callable` |
| 宣言された操作と配線の表が一致する | `test_operations_match_wiring_table` |
| mod.json の形と、操作に対応する関数の実在 | `test_required_keys_and_id`、`test_every_operation_has_real_function` |
| フォルダの事前検査（使えるファイルの有無） | `test_folder_with_usable_files_passes`、`test_empty_folder_is_rejected` |
