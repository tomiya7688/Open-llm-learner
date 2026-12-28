# Safetensors のヘッダ検査（Issue #66）

> 状態: 実装済み（ヘッダ検査の純関数と assist op まで）。ファイル入出力は未対応です。

## 要約

本書は、Safetensors 形式のヘッダを検査する純粋な関数と、その呼び出し口（assist op）を定めます。
入力はバイト列で、呼び出し元が渡します。この層はファイルを読まず、テンソルのデータ部も読まず、書き出しも行いません。
出力は、各テンソルの名前・dtype・shape・データ部内の範囲（start・end）と、件数です。
誤った形式はすべて `ValueError`（日本語）にします。型の誤りも `ValueError` にし、呼び出し口だけ `params` の型の誤りを `TypeError` にします。

実装は `core/cmd/mods/train/safetensors_header.py`、呼び出し口は `core/cmd/mods/train/assist_ops_issue_bi.py` です。
試験は `test_safetensors_header.py` と `test_assist_ops_issue_bi.py` にあります。

## 目的

Open LLM Learner は、Safetensors を主要な持ち運び可能な重み形式として扱えるようにします。
Issue #66 は、単一ファイルと分割ファイル（sharded）の取り込み、メタデータの参照、正規の重み書き出し、アダプタ重みを求めています。
その最初の段階として、本書では「ヘッダを安全に読めること」を確かめる部分だけを扱います。

ヘッダを先に検査する理由は次のとおりです。

- ヘッダは JSON で、テンソルの位置（`data_offsets`）を持ちます。この位置が誤っていると、後段でデータ部を読むときに範囲外の読み取りが起きます。
- 先に全テンソルの範囲を確かめておけば、後段は検査済みの位置だけを使えます。
- 実行可能なコードを含まない形式であることを、ヘッダの形で確かめられます（Issue #66 の「executable code を前提にしない」）。

本書の範囲は、部分的なテンソル読み（lazy・partial tensor access）を妨げない設計にすることです。
そのため、ヘッダの検査はデータ部の中身に触れず、位置の情報だけを返します。

## 対象（Issue #66）

Issue #66 の内容（読み取り専用で確認した本文）は次のとおりです。

- 目的: Safetensors を主要な portable weight 形式として読み書きできるようにする。
- 依存: Model Artifact Format・Importer 共通 API の Issue、#26 Weight Export。
- やること: single/sharded の取り込み、metadata/reference、canonical weight export、adapter weights、lazy/partial tensor access を妨げない設計。
- 完了条件: 対応モデルの Weight Artifact を Safetensors で取り込み・書き出しできること、Canonical source として Project に保持できること、executable code を前提にしないこと。

本書の対象は、このうち「ヘッダを読んで位置を検査する」部分です。
取り込みの全体、書き出し、分割ファイルの結合、Project への保持は、後続の作業で扱います。

## 仕様

### 形式

Safetensors のバイト列は次の 3 つの部分からなります。

| 部分 | 長さ | 内容 |
|---|---|---|
| 長さの欄 | 先頭 8 バイト | ヘッダの長さ N。リトルエンディアンの uint64 |
| ヘッダ | 続く N バイト | UTF-8 の JSON オブジェクト |
| データ部 | 残り | テンソルのバイト列。ヘッダの `data_offsets` が指す範囲 |

ヘッダの JSON では、キー `__metadata__` 以外の各キーがテンソル名です。
各テンソルは `dtype`・`shape`・`data_offsets`（`[start, end]`）を持ちます。
`data_offsets` はデータ部の先頭を 0 とする相対位置です。

### 関数 `parse_header(data)`

入力は `bytes` または `bytearray` です。それ以外は `ValueError` にします。

戻り値は次の形の `dict` です。

```
{
  "tensors": [
    {"name": "テンソル名", "dtype": "F32", "shape": [2, 2], "start": 0, "end": 16}
  ],
  "count": 1
}
```

- `tensors` は、ヘッダに書かれた順序の一覧です。
- `count` は `tensors` の件数です。
- `__metadata__` は一覧に入れず、読み飛ばします。

### 検査の規則

検査は次の順に行います。どれか 1 つでも違反すれば `ValueError` にします。

1. 入力が `bytes` または `bytearray` であること。
2. 入力が 8 バイト以上あること。
3. 長さの欄 N が 2 以上であること（空の JSON オブジェクト `{}` の 2 バイトを下限とします）。
4. 入力が `8 + N` バイト以上あること。
5. ヘッダが UTF-8 として読めること。
6. ヘッダが JSON として読めること。
7. JSON の最上位がオブジェクトであること。
8. 各テンソルの定義がオブジェクトであること。
9. `dtype`・`shape`・`data_offsets` の 3 つの項目があること。
10. `dtype` が対応する一覧に含まれること。
11. `shape` が、0 以上の整数だけの配列であること（空の配列はスカラーとして通します）。
12. `data_offsets` が、2 つの整数の配列であること。
13. `start` が 0 以上で、`start <= end` であること。
14. `end` が、データ部の長さ（入力の長さから `8 + N` を引いた値）以下であること。

整数の判定では `bool` を整数として扱いません。`True` や `False` は `ValueError` にします。

### 対応する dtype

`F16`・`BF16`・`F32`・`F64`・`I8`・`I16`・`I32`・`I64`・`U8`・`BOOL` の 10 種類です。
この一覧は `ALLOWED_DTYPES` にあり、試験はこの全部が通ることを確かめます。

### 呼び出し口（assist op）

操作名は `utility_safetensors_header` です。`OPS` の辞書にこの名前だけを登録します。

入力は `params` という `dict` で、`data_hex` を持ちます。`data_hex` は 16 進数の文字列です。
戻り値は `{"header": parse_header(バイト列)}` です。

| 状況 | 例外 |
|---|---|
| `params` が `dict` でない | `TypeError` |
| `data_hex` が無い | `ValueError`（「必須の項目がありません: data_hex」） |
| `data_hex` が文字列でない | `ValueError` |
| 16 進数として読めない（桁数の誤りなど） | `ValueError` |
| ヘッダが検査に通らない | `ValueError`（`parse_header` の例外をそのまま渡す） |

### エラーの表示

すべてのエラーメッセージは日本語です。テンソルの問題は、テンソル名を含めて示します。
例として「テンソル w の終了位置 4 がデータ部の長さ 2 を超えています。」のように書きます。

### コメントの書き方

新規に作った関数は、宣言の直前に日本語の JSON 風コメントを 1 行で書きます。
キーは「責務」「処理」「引数」「戻り値」「エラー」です。
このコメントは有効な JSON として読める形にし、試験で確かめます。

## 試験

試験は標準ライブラリの `unittest` だけを使います。外部ライブラリは使いません。
入力の Safetensors は、試験の中で小さなバイト列として組み立てます。ファイルは使いません。

### `test_safetensors_header.py`（22 件）

正しいヘッダの試験（8 件）:

- 1 つのテンソルが、名前・dtype・shape・範囲を持って返ること。
- 複数のテンソルが、ヘッダの順序で並ぶこと。
- `__metadata__` が一覧に入らないこと。
- テンソルが無い `{}` が件数 0 になること。
- ヘッダの範囲より後ろに余分なデータがあっても通ること。
- 空の shape（スカラー）が通ること。
- 対応する dtype がすべて通ること。
- `bytearray` を入力にできること。

誤ったヘッダの試験（14 件）:

- `bytes` でない入力。
- 8 バイトに満たない入力。
- ヘッダ長が 2 未満の入力。
- ヘッダ長に対してデータが足りない入力。
- UTF-8 でないヘッダ。
- JSON として読めないヘッダ。
- 最上位が配列の JSON。
- 対応しない dtype（`F8`）。
- 開始が終了より後ろの範囲。
- 終了がデータ部を超える範囲。
- 負の開始位置。
- 文字列の開始位置。
- 負の次元を持つ shape。
- `dtype` などの項目が欠けたテンソル定義。

### `test_assist_ops_issue_bi.py`（8 件）

- `OPS` が操作名 `utility_safetensors_header` だけを持ち、`run_safetensors_header` に対応すること。
- 正しい 16 進数が `header` の下にテンソルの一覧を返すこと。
- 戻り値が `header` キーだけを持つこと。
- `params` が `dict` でない時に `TypeError` になること。
- `data_hex` が無い時に `ValueError` になり、メッセージに `data_hex` が含まれること。
- `data_hex` が文字列でない時に `ValueError` になること。
- 桁数が奇数の 16 進数が `ValueError` になること。
- 16 進数は正しくても、ヘッダが誤っていれば `ValueError` が伝わること。

### 実行の手順

```
cd core/cmd/mods/train
python3 -m unittest test_safetensors_header test_assist_ops_issue_bi -q
python3 -m py_compile safetensors_header.py assist_ops_issue_bi.py
```

成功の時は最後の行に `OK` が出ます。
`py_compile` は、エラーなしで終わることを確かめます。

### 試験の方針

- 正しい入力と誤った入力の両方を試験します。
- 誤った入力は、例外の種類（`ValueError` か `TypeError`）で確かめます。
- メッセージの細かい文字列は、必要な箇所（`data_hex` など）だけを確かめます。
- 入力はすべて試験の中で作ります。外部ファイルへの依存はありません。

## 未対応

本書の範囲に入れないものは次のとおりです。後続の作業で扱います。

- ファイルの読み込み: パスを受け取ってファイルを開くことはしません。バイト列は呼び出し元が渡します。
- テンソルのデータ部の読み込み: `data_offsets` の範囲にあるバイト列は、読み取らずに位置だけを返します。
- ファイルの書き込み: Safetensors を書き出すことはしません。canonical weight export は #26 の範囲です。
- 分割ファイル（sharded）: `model.safetensors.index.json` の解釈と、複数ファイルの結合はしません。
- shape と dtype の整合: `shape` の積と dtype のバイト数から、`end - start` が一致するかは確かめません。
- メタデータの意味づけ: `__metadata__` の中身（`format` などの値）は読み飛ばし、解釈しません。
- アダプタ重み（adapter weights）: LoRA などの種類の判定はしません。
- 部分読み（lazy/partial tensor access）の実装: 位置の情報を返すところまでで、データ部を読む仕組みは作りません。
- 大きなヘッダの上限: ヘッダ長に上限を設けていません。大きな値を渡すと、入力の長さの確認で拒否されます。
- 実機の試験: 実際の Safetensors ファイル（大きなモデルや分割ファイル）での試験は行っていません。本書の試験はすべて、合成したバイト列による試験です。

これらの未対応は、Issue #66 の完了条件を満たすために必要な後続作業です。
本書の完了は、ヘッダ検査の純関数と呼び出し口が、試験とともに動くことまでです。

## 後続作業

後続作業は次の順に進める想定です。

1. ファイルを開いてヘッダ長とヘッダを読む層（呼び出し元の入出力）を作る。この層は `parse_header` を呼ぶだけにする。
2. shape と dtype のバイト数から、`end - start` の整合を確かめる検査を加える。
3. 分割ファイルの index を読み、各シャードのヘッダを本書の検査で確かめる。
4. Weight Artifact の取り込みと Project への保持を、Model Artifact Format の共通 API に合わせる。
5. canonical weight export（#26）と、書き出し後の再読み込みによる確認を行う。

各段階は、本書の仕様を変えるときに、設計書と試験を同じ作業で更新します。
