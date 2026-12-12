# Dataset Contract

> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. 目的

Dataset Contractは「このTaskのTraining Exampleが何を意味するか」を定義します。

CSV/JSONL/DB等の物理形式そのものではありません。

同じCSVでも、どのColumnがInputでどのColumnがTargetかをMappingしてTaskへ接続します。

## 2. 例: Classification

Contract:

```json
{
  "id": "official.dataset.text-classification.v1",
  "inputs": {
    "text": {"type": "string"}
  },
  "targets": {
    "label": {"type": "string"}
  }
}
```

Dataset Mapping:

```json
{
  "source": "dataset.csv",
  "map": {
    "sentence": "inputs.text",
    "category": "targets.label"
  }
}
```

## 3. 例: Code Transform

```json
{
  "inputs": {
    "source": {"type": "string"},
    "instruction": {"type": "string"}
  },
  "targets": {
    "result": {"type": "string"}
  }
}
```

Structured Edit RecipeではTarget Contractを変更できます。

## 4. Preflight

Dataset MODはContractに基づいて:

- missing field;
- type mismatch;
- empty target;
- label distribution;
- duplicate;
- sequence/token length;
- train/validation/test split;
- leakage risk;
- invalid structured target;

等を検査できます。

どの検査を提供するかはMOD次第です。

## 5. Dataset Split

ProjectはSplitを明示的に記録します。

```text
train
validation
test
```

Skill evolutionやModel selectionではvalidationとtestを混同しません。

## 6. Generated / Teacher-labeled Data

Dataset Contractは人手Labelだけを前提にしません。

Teacher Model、Rule、既存Program、Simulation等で生成したDataも同じContractへ入れられます。

Origin metadataを保持できるようにします。

## 7. Versioning

Contract IDとVersionを持ちます。

Dataset自体のDigest/Versionとは別です。

Task/Recipe側は対応Contract Versionを宣言できます。

## 8. 実装状況（学習MOD の Preflight）

- 実装済み: ラベル付きの行（`ラベル<TAB>文`）の Preflight（op: `preflight`）。`preflight.py` が次を検査する。
  - 阻害する誤り（`ok` を false にする）: タブの無い行、空の正解（ラベル）、空の文、1 字の上限（2000 字）を超える文。
  - 警告（`ok` は変えない）: 同じ行の重複、件数が 2 件未満のラベル、評価データ（`reference`）の文が学習の文と一致する数（漏えい）。
- 報告の項目: `ok`・`rows`・`labels`（ラベルごとの件数）・`errors`・`warnings`・`duplicates`・`leaked`（reference 無しは null）。誤りと警告は最大 20 件まで返す。
- 試験: `test_preflight.py` の 7 件、`test_preflight_edges.py` の 9 件（空の正解・空の文、上限ちょうど、バイト数、タブの無い行、UTF-8 以外、上限の不正値、重複）と Go の `TestPreflightOverGo`。
- 系列長: `max_bytes` を渡すと、文の UTF-8 バイト数がその上限を超える行を阻害する誤りにする（試験は `test_preflight.py` の 1 件を追加）。
- token 数: `tokenizer_dir`（BPE の成果物）と `max_tokens` を渡すと、その tokenizer で数えた token 数が上限を超える行を阻害する誤りにする（op は `preflight_op`）。
- 画像付きデータ（img2txt）: `image_preflight`（`image_preflight.py`）が、`{pixels, text}` の一覧を検査する。阻害する誤りは、矩形でない画像・4 の倍数でない大きさ・0〜255 の整数でない画素・濃淡と色の混在・空の説明。警告は同じ説明の重複。試験は `test_image_preflight.py` の 5 件と Go の `TestImagePreflightOverGo`。
- 分割の境界値: `test_split_edges.py`（5 件）で、学習と検証・検証と評価の重なり、件数は重複を含み重なりは一つにまとめること、空白だけの行、空のファイルを確かめる。
- 分割（Split、§5）: `split_check`（`split_check.py`）が train・validation（省略可）・test の件数と、分割どうしの重なりを数える。train と test、validation と test、train と validation の重なりは阻害する誤りにする。試験は `test_split_check.py` の 4 件と Go の `TestSplitCheckOverGo`。
- 構造化 Target: `target_json_check`（`target_json.py`）が JSONL の各行の `target` を検査する。`target` は JSON オブジェクト（文字列で包まれていれば読み直す）で、`required_keys` の欠けと `types`（string・number・boolean・array・object）の違いを、行番号つきで阻害する誤りにする。number は bool を含まない。試験は `test_target_json.py` の 6 件と Go の `TestTargetJsonOverGo`。
- 複数列の Contract: `contract_check`（`contract_columns.py`）が JSONL の各行を、Contract の `inputs` と `targets` の列に照らす。列の欠けと型の違い（string・number・boolean・array・object。number は bool を含まない）を、行番号つきで阻害する誤りにする。Contract の形が不正なら INVALID_INPUT。試験は `test_contract_columns.py` の 5 件と Go の `TestContractCheckOverGo`。
- 画像付きデータの Contract: 列の型 `image` を追加しました。画像は矩形・縦横が 4 の倍数・画素は 0〜255 の整数の時だけ通り、`image_preflight` と同じ規則で検査します（試験は `test_contract_columns.py` の 1 件を追加）。
- 未実装: なし（Dataset Contract の列と型の検査は、この範囲で実装済み。Dataset MOD の全体は作業候補の外）。

## 9. Dataset Mapping（実装済み）

- 実装: `dataset_map` は、元の JSONL の列を `mapping`（元の列 → `inputs.名前` か `targets.名前`）で Contract の列へ移し、移した JSONL を `contract_check` で検査します。欠けた列は行番号で報告し、移せた行が一つも無ければ拒否します。
- 規則: 宛先は `inputs.` か `targets.` で始まり、名前に `.` を含まないこと。区分が違っても同じ名前の宛先は重複として拒否します（検査は列の名前で行うため）。Contract が不正なら何も書き出しません。
- 試験: `test_dataset_map.py`（6 件）と Go の `TestDatasetMapOverGo`。
- 型の変換（明示のみ）: 宛先を `{"to": "inputs.名前", "as": "number"}` の形で書いた列だけ変換します。`number` は数と数字の文字列（有限な値）、`boolean` は `true`・`false`（大文字小文字は問わない）、`string` は文字列だけを受け付けます（変換はしません）。bool は number にしません。
- 変換できない行は `bad_types` に行番号（先頭 20 件）で報告し、書き出しません。`as` に未知の型名・`to` と `as` 以外のキーは拒否します。
- 限界: 変換しない列の型は、Contract の検査（`check`）で報告します。

## 言語ルール・文書ルールの教師データ（U266）

- 実装: `core/cmd/mods/train/rules_teach.py`。ops は `rules_build` と `rules_evaluate` です。
- ルール: `max_line_chars`（行の最大字数）、`must_start_with`・`must_end_with`（先頭・末尾）、`must_contain`（含む文字列）、`forbidden`（禁止の文字列）を使えます。未知の規則と型の誤りは拒否します。
- 教師データ（`rules_build`）: 例のうち、ルールに違反するものは入れず、件数を `rejected` に数えます。合う例が 1 つも無い時は拒否します。例は空行で区切って書きます。
- 評価（`rules_evaluate`）: プロンプトごとに生成し、適合した割合（`pass_rate`）と違反の種類ごとの件数（`violations`）を返します。
- 制限: 規則は、文字列の検査に限ります。文法や文書の構造の検査は含みません。教えたルールが生成に効くかは、学習の量と評価の結果で判断します。

## 規則の評価の Go 入口の試験（U295）

- 試験 `core/cmd/mods/train/rules_roundtrip_test.go` の `TestRulesRoundTripOverGo` で、Go の入口から rules_build → train → rules_evaluate を通します。違反の例が教師データに入らないこと、適合率と総数が返ることを確かめます。

## 10. 人の修正ラベルと生成元 metadata（U524、実装済み）

- 実装: `human_labels.py`。1 件のラベルは `original`・`corrected`・`source`（`{name, row}`。ファイル名と行番号だけで、絶対パスは記録しない）・`reviewer`（利用者が付けた識別子。氏名などの個人情報は入れない）を持ちます。
- `record_correction` は修正を記録し、`original` と `corrected` が同じなら `changed` を false にします。`write_labels` は changed が false の記録を保存しません。
- 生成元 metadata（`build_metadata`）は、生成時刻（UTC、`generated_at`）・入力の digest（`input_digest`、`dataset_manifest` の digest を使えます）・ツールの版（`tool_version`）です。
- `write_labels` は `atomic_write_json` で保存し、`read_labels` は必須項目・型・`changed` の整合を検査して、違えば ValueError にします。外部通信はしません。
- 試験: `test_human_labels.py` の 9 件（変更あり・なし、source の拒否、型の誤り、metadata、保存と読み込み、欠けと型違いの拒否、JSON でない入力、絶対パスが残らないこと）。
