# 利用の傾向の集計（Issue #85）

> 状態: 実装済み（純粋な標準ライブラリの集計部品と、要求の op の入口）

## 要約

この設計は、学習済みモデルの「実使用の傾向」を集計する部品を定めます。利用記録（use の名前と回数の組）を引数として受け取り、use ごとの回数、全体の合計、割合、上位の use を返します。処理は純粋関数だけで、ログ出力、ファイルの読み書き、通信を行いません。利用記録は外から渡されたデータとして扱い、そこに含めてよいのは use の名前と回数だけです。

集計の結果は、後続の Profile（構造の重要度の計算）や Prune Plan の入力になります。ただし、重要度の計算式そのものはこの部品の責務ではありません。この部品は「数えて、割って、並べる」ことだけを行います。

## 目的

Issue #85 は、学習済みモデルについて、実使用や Calibration の時にどの構造がどれだけ使われるかを測り、Prune Plan を作れる共通の境界を作ることを目的にしています。その最初の一歩として、利用記録を数字の要約に変える部品を用意します。

この部品の目的は次の三つです。

- 利用記録の列を、use ごとの回数にまとめること。
- 全体に対する割合と、多く使われた上位の use を決まった順番で返すこと。
- 上位の use を、学習の要求（op）として呼べるようにすること。

## 対象（Issue #85）

Issue #85 の完了条件のうち、この部品が扱うのは次の範囲です。

- Profile の入力となる「利用の回数」を、純粋関数として作ること。
- 要求の辞書から呼べる op（`utility_usage_profile`）を用意すること。

Issue #85 の残りの部分（Architecture ごとの Profile Strategy、Prune Plan の生成、Plan を適用して Parameter count や shape を変える経路、source model を壊さない保証）は、この設計の対象外です。それらは利用記録の集計結果を入力として、後続の作業で扱います。

依存する Issue は #20（Training MOD API）、#43（Model Capability）、#81（Task / Dataset Contract / Model Recipe）です。この部品はそれらの型や状態に依存しません。

## 仕様

### 1. 利用記録

利用記録は、次の形の辞書の列（list または tuple）です。

| 項目 | 型 | 条件 |
| --- | --- | --- |
| `use` | 文字列 | 空、または空白だけの文字列は不可 |
| `count` | 整数 | bool は不可。0 以上 |

辞書のキーは `use` と `count` の二つだけです。余分な項目（利用者を特定できる値など）を含む記録は、ValueError にします。これは、記録に個人情報を含めないという方針を、入力の段階で守るためです。

### 2. 集計関数 `profile(records, top=3)`

戻り値は次の形の辞書です。

```
{"total": 合計, "counts": {use: 回数}, "shares": {use: 割合}, "top": [use の名前]}
```

処理は次の順に行います。

1. `top` を検査します。bool、整数でない値、1 未満は ValueError です。
2. `records` を検査します。列でない場合は ValueError です。
3. 各記録を検査し、同じ use の `count` を合計して `counts` を作ります。
4. `total` は `counts` の合計です。
5. `shares` は `count / total` を小数点以下 4 桁に丸めた値です。合計が 0 の時は、割り算をせずに全件の割合を 0.0 にします。
6. `top` は回数の多い順に並べ、同数の時は use の名前の順にします。先頭から `min(top, 件数)` 件を取ります。

`records` は書き換えません。結果は引数に依存して決まり、同じ入力には常に同じ出力を返します。

### 3. 要求の op `utility_usage_profile`

`assist_ops_issue_bg.OPS` に `utility_usage_profile` を登録し、`run_usage_profile(params)` を呼びます。

- `params` は辞書でなければなりません。辞書でない時は TypeError です。
- `records` は必須です。無い時は、日本語の ValueError を出します。
- `top` は任意で、省略時は 3 です。
- 戻り値は `{"profile": profile(...)の戻り値}` です。

この op は、既存の補助機能の op（`assist_ops.py` の形）と同じく、学習の状態や資源には触れません。

### 4. 型とエラー

入力の誤りは、すべて ValueError（日本語の文言）で通知します。要求の型の誤り（辞書でない）だけは TypeError です。ログは出さず、例外の文言だけで利用者に伝えます。

## 試験

試験は標準ライブラリの unittest で書き、次のコマンドで実行します。

```
cd core/cmd/mods/train && python3 -m unittest test_usage_profile test_assist_ops_issue_bg -q
```

### 1. `test_usage_profile.py`（19 件）

- 基本の集計（合計、回数、割合、上位）。
- 同じ use の回数の合算。
- 合計が 0 の時の割合が 0.0 になること。
- 記録が空の時の結果。
- top の既定値 3 と、件数より大きい top。
- 回数が同じ時の名前順。
- 割合の四捨五入（4 桁）。
- 引数の書き換えがないこと。
- top の不正（0、bool、文字列）の ValueError。
- records の不正（列でない、辞書でない）の ValueError。
- 余分な項目を持つ記録の ValueError。
- use が空、空白だけの ValueError。
- count の不正（bool、負の数、小数）の ValueError。

### 2. `test_assist_ops_issue_bg.py`（8 件）

- OPS への登録と、呼ぶ関数の対応。
- top の既定値と戻り値の形。
- top の指定。
- params が辞書でない時の TypeError。
- records が無い時の ValueError。
- top と records の不正が、ValueError として出ること。
- 空の records の結果。

### 3. 検査

- `python3 -m py_compile` で、二つのモジュールが構文的に正しいことを確かめます。
- 各 def の直前には、日本語の JSON 風コメント（責務・処理・引数・戻り値・副作用・エラー）を置きます。

## 未対応

この設計は次のことを行いません。後続の作業で扱います。

- 個人データの収集。利用記録は、利用の名前と回数だけを受け取ります。利用者の識別子、時刻、入力の内容、会話の文章などは扱いません。将来、記録の元を作る部分を作る場合も、同じ制限を守ります。
- ログの出力。この部品は logging や print を使いません。失敗は例外の文言で伝えます。
- ファイルの入出力。利用記録は引数として渡されるものだけです。Usage Profile の artifact（`schemas/model-usage-profile.schema.json`）への保存と読み込みは、後続の作業で行います。
- Prune Plan の生成と適用。`schemas/prune-plan.schema.json` に合わせた生成、protected structure の指定、Parameter count や shape が実際に変わる経路（Structural Compaction）は対象外です。
- Architecture ごとの Profile Strategy。Dense Transformer と MoE の対象単位（attention head、MLP neuron、expert、router path など）の宣言は、後続の作業で行います。
- importance の計算式（activation magnitude、gradient sensitivity、ablation impact、gate/routing statistics、redundancy など）。この部品は計算式を知らず、外から渡された回数だけを数えます。
- Profile Dataset の明示。どの dataset で測った記録かを残す仕組みは、後続の作業で定めます。
- unstructured sparsity と実計算量の区別。この部品は計算量に触れません。
- 大量の記録に対する性能の最適化。現在は一回の走査で集計し、並べ替えは use の数に対して行います。

## 関連

- Issue #85（利用の傾向の集計と Prune Plan の共通境界）
- `docs/design/iterative-prune-retrain.md`（反復的な剪定と再学習）
- `core/cmd/mods/train/assist_ops.py`（既存の補助機能の op の形）
