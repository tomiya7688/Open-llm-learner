# 固定予算の容量の再利用の計画（Issue #89）

> 状態: 実装済み（計画の純粋関数と op の入口）。学習・重みの複写は含みません。

## 要約

総パラメータ予算を固定したまま、使用率の低い単位（層またはブロック）を取り除き、その分を新しい容量として再配置するための「計画」を立てる純粋関数を置きます。
この機能は標準ライブラリだけで動き、何も学習せず、重みも複写しません。単位のサイズと使用率は入力のデータとして受け取ります。
公開の入口は `recycle_schedule.plan_recycle` と、op の `utility_recycle_plan`（`assist_ops_issue_bd.OPS`）です。

## 目的

Issue #89 の目的は、総パラメータ予算を固定したまま、低価値の構造を削除し、そのパラメータ分を新しい容量（Fresh Capacity）として再配置・重点学習することです。
例えば 3.0B のモデルで 0.5B を再利用すると、残る 2.5B と新しい 0.5B を合わせて 3.0B のままになります。

今回の作業は、そのうち「どの単位を再利用するかを決める計画」だけを切り出したものです。
学習の手順、保持と新規の学習率の方針、評価と巻き戻しは、後続の作業で扱います。

## 対象（Issue #89）

Issue #89 の本文から、本作業が対象にする範囲を次のように絞ります。

- Cycle の 3（低価値の容量を削除）に当たる部分の計画を立てる。
- 制約は「retained + fresh <= configured total_parameter_budget」とする。本作業では、再利用後の残りの合計が予算以下であることを確かめる。
- 成果物のうち capacity-reallocation-plan に近い形（ラウンドごとの再利用・残り・合計）を返す。
- 依存（#85 の使用プロファイル、#88 の保持、#20 の学習 API、#81 のタスク）は、本作業では使わない。使用率は呼び出し側が与える数として扱う。

対象外は次の項目です。

- capacity-demand-profile の生成（Cycle の 1・4）
- Fresh Capacity への配置（Cycle の 5）
- 学習（Cycle の 6・7）、評価、採用と巻き戻し（Cycle の 8・9）
- 同じ場所への再成長、専門ブロック、MoE の expert の再利用などの配置方法

## 仕様

### 入力

`plan_recycle(units, budget_params, rounds)` の入力は次のとおりです。

| 名前 | 型 | 条件 |
| --- | --- | --- |
| `units` | list | 各要素は辞書。`name`（空でない文字列）・`params`（0 以上の整数）・`usage`（0 以上 1 以下の数）を持つ |
| `budget_params` | int | 0 以上の整数。総パラメータ予算 |
| `rounds` | int | 1 以上の整数。計画するラウンド数 |

名前の重複、型の誤り、範囲外の値は `ValueError`（日本語のメッセージ）にします。
真偽値（`True`・`False`）は整数や数として受け付けません。

### 式

1 ラウンドの規則は次のとおりです。入力の `working` は、そのラウンドに入る単位の列です。

1. `working` を使用率 `usage` の昇順に並べます。同じ使用率のときは名前の昇順にします。
2. 合計 `total` を、並べた単位の `params` の和とします。
3. `total > budget_params` の間、先頭の単位を再利用の列に入れ、その `params` を `total` から引きます。取り除く単位がなくなれば止めます。
4. 再利用されなかった単位を `kept` とし、`total` を `params_after` とします。

数式で書くと、次のとおりです。

```
total = Σ params(u)            （u は working の単位）
再利用は、使用率の低い順に total > budget となる間だけ行う
params_after = Σ params(k)      （k は kept の単位）
```

複数ラウンドでは、前のラウンドで残った単位（`kept`）を次のラウンドの `working` にします。
再利用された単位は以後のラウンドに入らないので、同じ単位が二度選ばれることはありません。

全体の判定は次のとおりです。

```
oversized = 予算を単独で超える単位の名前（params > budget_params）
within_budget = (oversized が空)
```

### 出力

戻り値は次の辞書です。

```
{
  "rounds": [
    {"round": 1, "recycle": [名前...], "kept": [名前...], "params_after": 整数},
    ...
  ],
  "oversized": 予算を単独で超える単位の名前の列,
  "within_budget": 真偽値（oversized が空の時だけ真）
}
```

`round` は 1 から始まる番号です。`recycle` と `kept` は、使用率の順に並んだ名前の列です。

### op の入口

`assist_ops_issue_bd.OPS` に `utility_recycle_plan` を登録します。
`run_recycle_plan(params)` は、`params` の `units`・`budget_params`・`rounds` を `plan_recycle` に渡し、`{"plan": 結果}` を返します。

- `params` が辞書でない時は `TypeError` にします。
- 三つの項目のどれかが欠けている時は、欠けた項目名を含む `ValueError`（日本語）にします。
- 値の誤りは `plan_recycle` の `ValueError` をそのまま出します。

### 性質

この式には次の性質があります。試験で確かめています。

- 予算以下の入力は、再利用なしで合計をそのまま返します。
- 再利用は使用率の低いものから順に行います。
- 再利用の列と残りの列を合わせると、入力の単位と一致します。
- 入力の辞書は書き換えません。
- 同じ入力からは、常に同じ結果が出ます（乱数や時刻を使いません）。

注意点として、取り除く単位がなくなるまで合計を下げるため、合計の比較では判定できません。そこで判定は「予算を単独で超える単位が無いこと」に改めました（以前は常に真でした）。
再利用で取り除いたパラメータを、後で新しい容量として予算内に戻す処理を入れた時に、この判定は意味を持ちます。
その処理は未対応です（下の「未対応」を参照してください）。

## 試験

試験は `core/cmd/mods/train/test_recycle_schedule.py` と `core/cmd/mods/train/test_assist_ops_issue_bd.py` にあります。
実行は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_recycle_schedule test_assist_ops_issue_bd -q
```

### recycle_schedule の試験（19 件）

- 予算以内では何も再利用しないこと。
- 使用率の低い単位から取り除くこと。
- 必要なだけ順に取り除き、残りの合計が予算以下になること。
- 予算が小さい時に、すべての単位が取り除かれて合計が 0 になること。
- 使用率が同じ時は名前の順になること。
- 単位が空の時に、予算以内と判定されること。
- 複数ラウンドで、残った単位だけが次のラウンドに入ること。
- 再利用された単位が二度選ばれないこと。
- 入力の辞書を書き換えないこと。
- 名前の重複、単位の型、項目の欠け、負の数、小数、真偽値、範囲外の使用率、予算、ラウンド数、空の名前を `ValueError` で拒むこと。

### assist_ops_issue_bd の試験（6 件）

- `OPS` に `utility_recycle_plan` が登録されていること。
- 正しい要求から `plan` が返ること。
- 要求が辞書でない時に `TypeError` になること。
- 三つの項目のどれかが欠けた時に、項目名を含む `ValueError` になること。
- 値が不正な時に `ValueError` になること。
- 要求の辞書を書き換えないこと。

### 静的な確認

- `python3 -m py_compile` で二つのモジュールを確かめます。
- 各 `def` の直前の JSON 風コメントは、一行の有効な JSON であることを確かめます。

## 未対応

次の項目は、この作業では行いません。

- 学習: 保持の部分の凍結や低い学習率、新しい容量の高い学習率、統合の学習、親から子への蒸留は行いません。
- 重みの複写: 再利用した単位の重みを新しい容量へ写すことは行いません。サイズの計画だけを扱います。
- サイズは入力のデータです。実際のモデルの層やブロックの大きさを読むことはしません。呼び出し側が `units` に入れます。
- 使用率は与えられた数です。使用プロファイル（#85）からの算出は行いません。
- 保持の評価（#88）、タスクの評価と採用・巻き戻し（#81、#20）は行いません。
- capacity-demand-profile と capacity-reallocation-plan のスキーマへの適合の検査は行いません。
- Fresh Capacity の配置（同じ場所への再成長、需要に応じた再配置、専門ブロック、MoE の expert の再利用）は行いません。
- 再利用した合計を、新しい容量として予算内に戻す処理は行いません。判定は `oversized` の有無で行い、予算を単独で超える単位がある時は偽になります。
- Model Builder での Grow・Compress・Recycle の選択とは連携しません。

## 関連

- Issue #89（容量の再利用）
- `docs/design/capacity-recycling.md`（容量の再利用の全体設計）
- `docs/design/capacity-recycling-budget-and-growth.md`（予算と成長の設計）
- 実装: `core/cmd/mods/train/recycle_schedule.py`、`core/cmd/mods/train/assist_ops_issue_bd.py`
- 試験: `core/cmd/mods/train/test_recycle_schedule.py`、`core/cmd/mods/train/test_assist_ops_issue_bd.py`
