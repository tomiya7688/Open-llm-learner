# 書き出しの計画と変換の可否（Issue #60・#61）

> 状態: 実装済み（計画のみ・変換は行いません）

## 要約

書き出し（export）を行う前に、元形式・先形式・量子化の組が固定の対応表にあるかを判定し、対応する場合は実行順の手順を返す標準ライブラリだけの計画器を作ります。計画器は変換もファイルの読み書きも行いません。対応表はコードに固定し、実行時に変更しません。

本書は、Runtime Exporter の共通境界（Issue #60）と、GGUF 変換基盤（Issue #61）の入口にあたる「書き出しの計画」を定めます。実際の変換は、後続の Exporter MOD が行います。

## 目的

Issue #60 は、Canonical Weight Artifact を外部 Runtime や Application が期待する形式へ出力する共通 Exporter 境界を求めています。Issue #61 は、llama.cpp や LM Studio、Ollama などから再利用できる GGUF 変換基盤を求めています。

両者に共通するのは、「この形式からこの形式へ、この量子化で書き出せるか」を、変換より前に決める仕組みです。本書の計画器は、その判定を一箇所にまとめます。

目的は次の3点です。

- 対応しない組や量子化を、変換の前に理由付きで拒否する。
- 対応する組について、読み込み・量子化・書き出しの順序を明示する。
- 判定を純粋な関数にして、試験で網羅的に確かめられるようにする。

## 対象（Issue #60・#61）

### Issue #60: Runtime Exporter の共通境界

- 対象: target runtime/profile・source model/artifact・adapter handling・quantization・output directory・target version/options のうち、計画に関係する元形式・先形式・量子化。
- 原則: canonical weights は変更しません。target 固有の処理は MOD 側に置きます。
- 完了条件のうち、本書では「Exporter が対応する format と quantization を宣言できる」部分を、対応表として実現します。source digest・exporter version・conversion metadata の保存は、変換を行う後続の作業で扱います。
- runtime.install（外部アプリへの導入）は本書の対象外です。権限対象の操作であり、計画器は触れません。

### Issue #61: GGUF 変換基盤

- 対象: supported canonical weights から GGUF への変換の可否と手順。
- 対応表の `("safetensors", "gguf")` が、GGUF への書き出しの入口になります。量子化は `q4_0`・`q8_0`・`f16` から選びます。
- metadata・ファイル名の規則・split GGUF は、変換を行う後続の作業で扱います。

## 仕様（対応表）

### 量子化の全体集合

`QUANTS = ("q4_0", "q8_0", "f16", "bf16", "none")` です。`none` は量子化なしを表す名前ですが、現在の対応表ではどの組の許可にも入れていません。そのため `none` を指定すると拒否されます。

### 対応表 SUPPORTED

| 元形式 | 先形式 | 許可された量子化 |
| --- | --- | --- |
| safetensors | gguf | q4_0, q8_0, f16 |
| pt | safetensors | f16, bf16 |
| safetensors | onnx | f16 |

対応表は `export_plan.py` の辞書 `SUPPORTED` として固定します。追加や変更は、コードと本書と試験を同じ作業で更新します。

### 判定の順序

`plan_export(source, target, quant)` は次の順に判定します。

1. 3つの引数が文字列でなければ `ValueError` を送出します。
2. 元形式が既知の形式名でなければ、拒否の結果を返します。
3. 先形式が既知の形式名でなければ、拒否の結果を返します。
4. 量子化が `QUANTS` にない名前なら、拒否の結果を返します。
5. 元形式と先形式の組が `SUPPORTED` になければ、拒否の結果を返します。
6. 量子化がその組の許可に入っていなければ、許可された量子化の一覧を添えて拒否の結果を返します。
7. すべて満たせば、次の手順を返します。

- `読み込み: <元形式>`
- `量子化: <量子化名>`
- `書き出し: <先形式>`

### 戻り値

戻り値は次の3キーを持つ dict です。

- `ok`: 対応するなら `True`、拒否なら `False`。
- `steps`: 対応するなら手順の文字列の一覧。拒否なら空の一覧。
- `reason`: 拒否なら日本語の理由。対応するなら空文字。

未知の形式名や量子化は例外にせず、`ok` が `False` の戻り値で返します。例外になるのは引数の型の誤りだけです。

### 操作の登録

`assist_ops_issue_bh.py` は、操作名 `utility_export_plan` で `run_export_plan` を登録します。

- 入力: `{"source": ..., "target": ..., "quant": ...}` の dict。
- 出力: `{"plan": plan_export(...)}`。
- `params` が dict でなければ `TypeError`。
- 必須キーが無ければ、足りないキー名を含む日本語の `ValueError`。

### 変換を行わないこと

本書の計画器は次を行いません。

- モデルの重みの読み込み。
- 量子化の計算。
- 出力ファイルの作成や書き込み。
- 外部アプリへの導入（runtime.install）。
- ネットワークや外部プロセスへのアクセス。

## 試験

試験は標準ライブラリの `unittest` で行い、次の2ファイルに分けます。

### test_export_plan.py

次の観点を確認します。

- 対応する3組と、その許可された量子化がすべて `ok` になること。
- 手順が `読み込み`・`量子化`・`書き出し` の順になること。
- 対応しない組、逆向きの組、許可されない量子化が拒否されること。
- `none` が対応表の許可に無いため拒否されること。
- 未知の元形式・先形式・量子化、空文字が例外ではなく拒否の結果になること。
- 文字列でない引数が `ValueError` になること。
- 量子化の全体集合と、対応表の内容が仕様どおりであること。
- 戻り値のキーが `ok`・`steps`・`reason` の3つだけであること。
- 変換や書き込みに関係する名前を持たないこと。

### test_assist_ops_issue_bh.py

次の観点を確認します。

- 対応する依頼が `plan` の下に `ok` の計画を返すこと。
- 対応しない依頼が例外にならず、拒否の計画を返すこと。
- 戻り値が `plan` キーだけを持つこと。
- 余分な項目が判定を変えないこと。
- `params` が dict でなければ `TypeError` になること。
- 必須キーが無ければ、日本語の `ValueError` で欠けた名前が示されること。
- 操作の登録辞書に `utility_export_plan` だけがあり、`run_export_plan` に対応すること。

### 実行方法

```
cd core/cmd/mods/train && python3 -m unittest test_export_plan test_assist_ops_issue_bh -q
python3 -m py_compile export_plan.py assist_ops_issue_bh.py
```

## 未対応

次の事項は本書の範囲外であり、未対応です。

- 変換そのもの（重みの読み込み・量子化・書き出し）。計画は手順を示すだけで、実行しません。
- 出力ファイルの作成、ファイル名の規則、ディレクトリへの書き込み。
- 対応表の動的な変更。対応表はコードに固定し、実行時に変更しません。
- `none` を含む量子化なしの書き出しの許可。
- 対応表にない形式（tflite・npz など）の追加。
- source digest・exporter version・conversion metadata の保存。
- GGUF の metadata、split GGUF、adapter の merge。
- runtime.install（外部アプリへの導入）と、その権限制御（host.filesystem.write・host.process など）。
- Runtime Exporter の登録機構（プロファイルの宣言や差し替え）。計画器は対応表だけを持ちます。
- llama.cpp・LM Studio・Ollama など個別の Runtime 向けの処理。これらは MOD 側に置きます。
- 対応表の組の数の拡張や、組ごとの追加の検証（ハッシュ照合など）。

## 関連

- docs/runtime-export-v1-draft.md（Issue #60 の関連資料）
- core/cmd/mods/train/export_plan.py
- core/cmd/mods/train/assist_ops_issue_bh.py
