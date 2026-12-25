# 成果物形式と契約の検証（Issue #65・#81）

## 要約

この文書は、モデル成果物のメタ情報（Issue #65）と、学習の課題・データ・モデルレシピの契約（Issue #81）を検査する純粋な関数を説明します。実装は標準ライブラリだけで書き、ファイルを読まず、重みのハッシュも計算せず、変換も行いません。検査する辞書は呼び出し側が渡します。検査の結果は「合否」と「問題の文の一覧」にまとめ、欠けや型の誤りは例外ではなく問題として返します。学習の要求の op として `utility_contract_check` から呼べるようにします。

対象モジュールは `core/cmd/mods/train/artifact_contract.py`、op の入口は `core/cmd/mods/train/assist_ops_issue_am.py` です。試験は `test_artifact_contract.py` と `test_assist_ops_issue_am.py` にあります。

## 目的

Issue #65 は、Safetensors・PyTorch checkpoint・ONNX・Runtime 固有の形式を、Artifact class と format で判別して Importer・Exporter MOD へ渡せる共通の境界を作ることを求めています。Issue #81 は、Model Builder が LLM 前提にならないよう、Task・Dataset Contract・Model Recipe を独立した交換可能な定義として扱うことを求めています。

この段階では、その全体の仕組みのうち「メタ情報と契約の形が正しいか」を確かめる部分だけを作ります。形式ごとの読み取りや変換は含みません。Core に形式固有のパーサを置かないという原則を守るため、この検査は形式の中身を解釈しません。`format` は許可された文字列かどうかだけを見ます。

## 対象（Issue #65・#81）

- Issue #65: 成果物の形式（format）、パラメータ数、数値型（dtype）、SHA-256 の表記、ライセンスを、共通の形で検査する。
- Issue #81: 課題（task）、データセット（name・license）、モデル（base）、学習の手順数（steps）を、共通の形で検査する。Core は Task や Recipe の内部を解釈しません。
- 両方を合わせて、一つの合否と問題の一覧にまとめる。
- 学習の要求の op（`utility_contract_check`）から呼べるようにする。

## 仕様

### 成果物メタ情報（`validate_artifact`）

| 項目 | 必須 | 型 | 許される値・条件 |
|---|---|---|---|
| format | はい | 文字列 | `safetensors`・`gguf`・`onnx`・`pt` のいずれか |
| params | はい | 整数 | 1 以上。真偽値は整数として扱わない |
| dtype | はい | 文字列 | `fp32`・`fp16`・`bf16`・`int8` のいずれか |
| sha256 | はい | 文字列 | 小文字の16進数64文字 |
| license | はい | 文字列 | 空でない文字列（前後の空白だけの値は不可） |

### レシピ（`validate_recipe`）

| 項目 | 必須 | 型 | 許される値・条件 |
|---|---|---|---|
| task | はい | 文字列 | 空でない文字列 |
| dataset | はい | 辞書 | `name`（文字列）と `license`（文字列）を持つ |
| dataset.name | はい | 文字列 | 任意の文字列 |
| dataset.license | はい | 文字列 | 任意の文字列 |
| model | はい | 辞書 | `base`（文字列）を持つ |
| model.base | はい | 文字列 | 任意の文字列 |
| steps | はい | 整数 | 1 以上。真偽値は整数として扱わない |

### 合否（`check_all`）

| 引数 | 型 | 扱い |
|---|---|---|
| meta | 辞書 | 辞書でなければ `ValueError`（日本語） |
| recipe | 辞書 | 辞書でなければ `ValueError`（日本語） |

戻り値は `{"ok": 真偽値, "problems": [文字列]}` です。`problems` が空の時だけ `ok` が真になります。`validate_artifact` と `validate_recipe` の問題を順に連結して返します。引数の辞書は書き換えません。

### 学習の要求の op（`assist_ops_issue_am.py`）

| op 名 | 関数 | 入力 | 出力 |
|---|---|---|---|
| utility_contract_check | `run_contract_check` | `{"meta": 辞書, "recipe": 辞書}` | `{"result": check_all の戻り値}` |

- `params` が辞書でない時は `TypeError`。
- `meta` または `recipe` が無い時は `ValueError`（日本語）。
- `meta` や `recipe` が辞書でない時は、`check_all` の `ValueError` がそのまま出ます。

### 問題の扱い

- 欠けた項目と型の誤りは、例外ではなく問題の文として返します。
- 上位の引数（辞書の外の値）が辞書でない時だけ例外にします。
- `validate_artifact` と `validate_recipe` に辞書でない値を渡した時は、例外にせず一件の問題を返します。

## 試験

試験は標準ライブラリの `unittest` で書きます。実行は次のコマンドです。

```
cd core/cmd/mods/train && python3 -m unittest test_artifact_contract test_assist_ops_issue_am -q
```

### `test_artifact_contract.py`（23件）

- 正しい成果物メタ情報とレシピが問題なしになること。
- 四つの形式がすべて通ること。未対応の形式が問題になること。
- params が 0 や負数、または真偽値の時に問題になること。
- sha256 が大文字や長さの違う時に問題になること。
- 必須項目が欠けた時、欠けた項目ごとに問題になること。
- license が空白だけの時、dtype が列挙外の時に問題になること。
- task が空の時、dataset が辞書でない時、dataset.name が欠けた時に問題になること。
- model.base が欠けた時、steps が 0 や真偽値の時に問題になること。
- 辞書でない値が例外にならず一件の問題になること。
- `check_all` の合否、片方だけが誤る時の扱い、辞書でない引数の `ValueError`、引数が書き換わらないこと。

### `test_assist_ops_issue_am.py`

- op 名 `utility_contract_check` が登録されていること。
- 正しい要求が `result` の `ok` 真で返ること。
- 誤った meta が問題一覧で返ること。
- params が辞書でない時の `TypeError`。
- meta や recipe が無い時の `ValueError`（日本語）。
- meta が辞書でない時に契約モジュールの `ValueError` が出ること。

### 確認項目

- `python3 -m py_compile` で二つのモジュールが通ること。
- 関数の宣言直前の JSON 風コメントが、有効な一行の JSON であること。

## 未対応

この段階では次のことを行いません。今後の担当で扱います。

- 成果物のファイルを読むこと。`sha256` は記載された値の形だけを検査し、実際の重みのハッシュは計算しません。
- 重みのハッシュを計算すること。
- 形式の変換や Importer・Exporter の実行。形式ごとの読み取りは MOD の仕事です。
- Task や Recipe の内容の検証。`task` は空でない文字列かだけを見ます。Task の一覧や Recipe の候補の列挙は含みません。
- Dataset column から Contract への Mapping。
- Training MOD へ resolved Task・Recipe を渡す処理。
- 同じ Task に複数の Recipe を結び付ける処理。
- 検査の結果を Project や Package に記録すること。
- 数値の範囲の上限（params の上限など）。今は 1 以上であることだけを見ます。

これらは、Issue #65 と #81 の完了条件のうち、この段階の範囲外の項目です。
