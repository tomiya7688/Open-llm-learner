# アプリの純正Runtime専用の学習（U269）

> 目的: 純正Runtimeで速く動く成果物を作るため、学習の時点で構造と数値の形式を Runtime の制約に合わせる方法を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-10
> 関連: [アプリ純正の言語モデルRuntime](runtime-native.md)、[学習MODの設計](first-language-model-training.md)

Status: **draft**

## 1. 要約

学習の時点で `runtime_profile: "native"` を指定すると、構造と文脈長を純正Runtime の上限に収めます。既定（`generic`）の学習は変えません。速さの計測（fp32 と int8 の比較）は、既存の `inference_speed` が担います。

実装の範囲: 制約の検査（§4）、int8 の書き出し（`int8_export`、§3）、計測の記録（`profile.json`、§3・§4）です。

## 2. 制約（`runtime_profile: "native"`）

| 項目 | 制約 | 理由 |
| --- | --- | --- |
| 構造 | `arch` は `transformer` か `llama`。`n_layer` は 1 から 4、`d_model` は 512 以下 | 純正Runtime の推論を、この範囲で一定の時間に収める |
| 文脈長 | `context` を 256 で固定（指定があれば 256 のみ） | KV キャッシュの大きさを予測できるようにする |
| 数値 | 学習後に int8 の動的量子化（重みを整数、活性は fp32） | 推論の速さとサイズを改善する |
| 語彙 | バイト語彙（256）か、BPE（`vocab_merges` 1 以上） | 既存のトークナイザの規則をそのまま使う |

## 3. 手順

1. 学習（実装済み）: 既定の学習と同じ経路で、制約を検査してから学習する。範囲外の設定は入力の誤りとして拒否する。
2. 書き出し（実装済み）: `int8_export` は、密な `model.pt` の 2 次元の重みを行ごとの int8 と scale（fp32）で `model_int8.pt` に保存し、`quant.json` に形式・大きさ・元の大きさ・最大の誤差を書く。2 次元以外（バイアス・正規化）は fp32 のまま残す。読込みは `int8_store.load` で fp32 に戻す（計算は fp32）。
3. 計測（一部実装）: `inference_speed` が fp32・キャッシュ・int8 の生成時間と先頭の語の一致を返す。成果物の `profile.json` への記録は実装済みです（`speedup.py`・試験は `test_profile_record.py`）。

## 4. 試験

- 制約の検査（実装済み）: 範囲外の `n_layer`・`d_model`・`context`・構造と、不明な `runtime_profile` を拒否する。範囲内の学習が完了し、`generic` は制約を受けない（`test_runtime_profile.py`）。
- int8 の往復（実装済み）: 行ごとの誤差が scale の半分以内、全部 0 の行、保存と読込みの往復、記録の形式（`test_int8_store.py`）。Go の入口からの書き出し（`TestInt8ExportOverGo`）。
- 計測の記録（実装済み）: `speedup.bench` に `record: true` を付けると、結果を成果物の `profile.json`（形式 `open-llm-learner.profile`）に書く（`test_profile_record.py`）。

## 5. 制限

- int8 の重みは、読込みで fp32 に戻して計算します。int8 の計算そのもの（整数の行列積）は使っていないため、速さの改善は保存の大きさだけです。速さは `inference_speed` で別に測ります。
- 戻した重みは fp32 と完全には一致しません。誤差の上限は記録に残します。
- 純正Runtime の読込み（実装済み、U304）: `model.pt` も `sparse.pt` も無く `model_int8.pt` だけがある成果物を、fp32 に戻して読みます（`test_load_int8.py`）。
- GPU の計測は、この環境では行えません（CPU の計測だけ）。
