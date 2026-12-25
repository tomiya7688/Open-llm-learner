# Issue #154 適応的計算量（不確実性と予算に応じた推論ステップ配分）設計書

## 要約

本書は、Issue #154（P1 研究）の「不確実性と予算に応じて計算量を使い分ける適応的推論」の設計を定めます。
推論の反復回数を、出力の不確実性（エントロピー）と利用できる予算から決め、信頼度が閾値に達した時点で早期に止めます。
実装は標準ライブラリのみの純粋関数（`core/cmd/mods/train/adaptive_compute.py`）と、補助操作の対応表（`core/cmd/mods/train/assist_ops_issue_h.py`）から成ります。
実際のモデルの信頼度の取り方と、学習への組み込みは本書の対象外です（「未対応」の節を参照してください）。

## 目的

推論にかける計算量を入力ごとに変えることで、平均的な計算量を下げつつ、難しい入力には十分な計算を割り当てることを目的とします。
具体的には次の 3 点を満たす部品を用意します。

- 確率分布から不確実性（Shannon エントロピー）を求められること。
- 不確実性と予算から、実行するステップ数を決められること。
- 反復ステップを信頼度の閾値で早期に止め、節約できた計算量の割合を報告できること。

本書の部品は、モデルに依存しない数値計算に限ります。
モデルの呼び出しは、利用者が渡す `step_fn` に任せます。

## 対象（Issue #154）

Issue #154 の対象は次のとおりです。

- 不確実性の定義：予測確率分布のエントロピー。
- 計算量の配分：不確実性が大きいほど多くのステップ、小さいほど少ないステップを使う。
- 予算の制約：配分の結果を予算で頭打ちにする。
- 早期停止：信頼度が閾値に達したら、残りのステップを実行しない。
- 評価指標：実行しなかったステップの割合（節約率）を報告する。

## ファイル構成

| ファイル | 役割 |
|---|---|
| `core/cmd/mods/train/adaptive_compute.py` | 純粋関数（`entropy`・`choose_steps`・`should_stop`・`run_adaptive`・`compute_saved`） |
| `core/cmd/mods/train/assist_ops_issue_h.py` | 補助操作 `utility_entropy`・`utility_adaptive_steps` と対応表 `OPS` |
| `core/cmd/mods/train/test_adaptive_compute.py` | 純粋関数の単体試験 |
| `core/cmd/mods/train/test_assist_ops_issue_h.py` | 補助操作の単体試験 |

いずれも標準ライブラリのみを使い、外部パッケージには依存しません。

## 仕様

### 記号

- `p_i`：確率分布の各要素。`0 <= p_i <= 1`、`Σ p_i` は 1 から `1e-6` 以内。
- `n`：分布の要素数（分類の候補数）。
- `H`：不確実性（エントロピー、単位は nat）。
- `B`：予算（使ってよいステップ数の上限、1 以上の整数）。
- `m_min`, `m_max`：最小・最大ステップ数（`1 <= m_min <= m_max`、整数）。
- `c`：信頼度（`[0, 1]`）。`τ`：停止の閾値（`[0, 1]`）。

### 1. エントロピー（`entropy`）

Shannon エントロピーを nat 単位で求めます。

```
H(p) = - Σ_i p_i * log(p_i)      （p_i = 0 の項は 0 とする）
```

- 一様分布では `H = log(n)`、one-hot 分布では `H = 0` となります。
- 空リスト、範囲外の要素、bool、総和が 1 から `1e-6` 以上外れる入力は `ValueError` にします。
- 丸め誤差で `-0.0` が出る場合は `0.0` に正規化します。

### 2. ステップ数の決定（`choose_steps`）

不確実性を `[0, log(n)]` の範囲で `[0, 1]` に正規化し、ステップ数の範囲へ線形に写します。

```
r = min(H / log(n), 1)
s_raw = m_min + round(r * (m_max - m_min))
s = min(s_raw, B)
```

- `n` は既定で 2 とし、`num_classes` 引数で指定します。`n = 2` の既定値では `log(2)` が上限です。
- `round` は Python の四捨五入（偶数丸め）です。
- 予算 `B` は上限として働きます。`B < m_min` の時は `B` を返します。`B >= 1` なので結果は常に 1 以上です。
- 入力の検査は次のとおりです。`uncertainty` は有限な数で 0 以上、`budget` は 1 以上の整数、`min_steps` は 1 以上の整数、`max_steps` は `min_steps` 以上の整数、`num_classes` は 2 以上の整数。bool は拒否します。

### 3. 停止判定（`should_stop`）

```
stop = (c >= τ)
```

- `c` と `τ` は `[0, 1]` の有限な数です。範囲外や bool は `ValueError` にします。
- 等号を含みます。`c = τ` の時は停止します。

### 4. 早期停止付き反復（`run_adaptive`）

`step_fn(x, i)` を `i = 0, 1, ...` の順に呼びます。`step_fn` は `(output, confidence)` を返し、`confidence` は `[0, 1]` です。

```
for i in 0 .. max_steps - 1:
    (output, c) = step_fn(x, i)
    steps_used = i + 1
    if should_stop(c, τ): break
return {"output": output, "steps_used": steps_used, "confidence": c}
```

- 閾値に最初に達した時点で止めます。達しなければ `max_steps` まで実行します。
- `max_steps` は 1 以上の整数、`τ` は `[0, 1]` の数です。
- `step_fn` の戻り値が長さ 2 のタプルまたはリストでない時、`confidence` が範囲外の時は `ValueError` にします。

### 5. 節約率（`compute_saved`）

```
saved = 1 - steps_used / max_steps
```

- `1 <= steps_used <= max_steps` の整数を要求します。違反は `ValueError` にします。
- 全ステップを使った時は `0.0`、一回だけ使った時は `1 - 1/max_steps` になります。
- 値は `[0, 1)` の範囲に入ります。

### 補助操作（`assist_ops_issue_h.py`）

| 操作名 | 入力（dict） | 出力（dict） | 呼ぶ関数 |
|---|---|---|---|
| `utility_entropy` | `{"probs": list}` | `{"entropy": float}` | `entropy` |
| `utility_adaptive_steps` | `{"uncertainty", "budget", "min_steps"（省略時 1）, "max_steps"（省略時 8）}` | `{"steps": int}` | `choose_steps` |

- `params` が dict でない時は `TypeError` にします。
- 必要なキーが無い時は、欠けたキー名を含む日本語の `ValueError` にします。
- 対応表 `OPS` は操作名から実装関数への dict です。

## 試験

試験は `unittest` で行い、次のコマンドで実行します。

```
cd core/cmd/mods/train && python3 -m unittest test_adaptive_compute test_assist_ops_issue_h -q
```

構文の検査は次のとおりです。

```
cd core/cmd/mods/train && python3 -m py_compile adaptive_compute.py assist_ops_issue_h.py
```

### 試験の範囲

| 対象 | 主な観点 |
|---|---|
| `entropy` | 一様分布が `log(n)` に一致、one-hot が 0、0 の項の扱い、空・総和違反・範囲外・bool の拒否 |
| `choose_steps` | 不確実性 0 で最小、上限以上で最大、予算による頭打ち、`num_classes` による正規化、bool と負の値と順序違反の拒否 |
| `should_stop` | 閾値の等号、閾値未満で継続、範囲外の拒否 |
| `run_adaptive` | 早期停止（停止ステップと出力）、閾値に届かない時の全実行、`step_index` の順序、戻り値の形式違反、`max_steps` の検査 |
| `compute_saved` | 全実行で 0、部分実行で比率どおり、範囲外の拒否 |
| 補助操作 | 対応表の内容、既定値 1 と 8 の適用、予算による頭打ち、キー欠落の `ValueError`、`TypeError` |

## 既定値と設計上の判断

- `n` の既定値は 2 としました。二値分類を想定した既定であり、他の候補数では `num_classes` を渡します。
- `round` による丸めを採用しました。切り捨てにすると、上限付近の不確実性が最大ステップに届きにくくなるためです。
- 予算は最後に適用します。最小ステップ数より予算が小さい時は、予算を優先します。
- 停止判定は `c >= τ` の等号を含めます。閾値ちょうどの信頼度を「十分」と見なすためです。
- 純粋関数は副作用を持ちません。ログや乱数は扱いません。

## 未対応

次の事項は本設計の対象外です。実装も試験もしていません。

- **実際のモデルの信頼度の取り方**：本書の `confidence` は、利用者が `step_fn` から返す値です。モデルの出力 logits から最大確率を取るのか、温度スケーリングで較正するのか、アンサンブルの分散を使うのかは未決定です。較正の良し悪しは、別の評価で確かめる必要があります。
- **学習への組み込み**：適応的な計算量配分を学習の損失や方策に組み込むことはしません。本書の部品は推論時の判断に限ります。学習の損失関数、報酬、方策勾配は扱いません。
- **予算の単位**：`budget` はステップ数で表します。時間や計算量（FLOPs）、メモリでの予算は扱いません。
- **バッチ処理**：`run_adaptive` は 1 入力ずつ処理します。バッチごとの停止判定や、入力ごとに異なるステップ数の並列実行は扱いません。
- **GPU と並列実行**：本部品は CPU 上の純粋関数です。GPU 実行や推論サーバーへの組み込みは対象外です。
- **分布の要素数の自動推定**：`choose_steps` は `num_classes` を呼び出し側から受け取ります。分布から自動で求めることはしません。

## 今後の作業

1. 実モデルの信頼度（softmax の最大確率、較正後の確率など）を `step_fn` で返す小さな評価スクリプトを作り、閾値と節約率の関係を測ります。
2. 測定結果を基に、`τ` と `max_steps` の既定値を見直します。
3. 学習への組み込みを検討する場合は、別の Issue と設計書で扱います。

## 変更履歴

- Issue #154 の P1 研究として、純粋関数と補助操作、試験、本設計書を追加しました。
