# Issue #142 蒸留スケジュール・カリキュラム・可変容量の設計

## 要約

本書は、小型モデルの蒸留で使う3つの計算を、標準ライブラリだけの純粋な関数として定義します。3つの計算とは、教師と生徒の損失の混合割合、難易度順の学習順、段階的に広がるモデル幅の列です。補助操作の辞書（`OPS`）から dict で呼べるようにもします。

実装は `core/cmd/mods/train/distill_schedule_v2.py` と `core/cmd/mods/train/assist_ops_issue_f.py` にあります。試験は `test_distill_schedule_v2.py` と `test_assist_ops_issue_f.py` の合計29件です。

本書の範囲は計算の定義と検査までです。実際の蒸留の学習ループへの組み込みは行いません。学習ループへ接続する作業は、別の Issue で扱います。

## 目的

Issue #142 は、小型モデルの蒸留に関する P1 の調査項目です。調査は次の3点を扱います。

1. 蒸留で教師の損失と生徒の損失をどの割合で混ぜるか。
2. 難易度の低いサンプルから順に学習するカリキュラムをどう並べるか。
3. 学習の進行に合わせてモデルの幅（容量）を増やす可変容量の学習をどう計画するか。

この段階では、学習を実行せずに「割合・順序・幅の列が仕様どおりに出るか」を確かめられる部品を用意することを目的とします。部品を先に固定すると、後の学習ループへの接続時に式の解釈が揺れません。

## 対象（Issue #142）

- 対象は GitHub Issue #142（P1 研究：小型モデルの蒸留・カリキュラム・可変容量学習）です。
- 対象のファイルは次のとおりです。
  - `core/cmd/mods/train/distill_schedule_v2.py`（純粋な計算関数）
  - `core/cmd/mods/train/test_distill_schedule_v2.py`（計算関数の試験）
  - `core/cmd/mods/train/assist_ops_issue_f.py`（補助操作の辞書と2つの操作）
  - `core/cmd/mods/train/test_assist_ops_issue_f.py`（補助操作の試験）
  - `docs/design/issue-142-distill-schedule.md`（本書）
- 既存の `core/cmd/mods/train/distill_schedule.py` と `test_distill_schedule.py` は別の計画関数を持つため変更しません。名前の衝突を避けるため、本件の実装には `_v2` の接尾辞を付けています。

## 仕様（式）

記号は次のとおりです。`s` は現在の step、`T` は総 step 数（1 以上の整数）、`0 ≤ s ≤ T` です。

### 1. 教師の損失割合 `mix_weight(step, total_steps, teacher_first=True)`

進捗 `p = s / T` を使います。

- `teacher_first=True` のとき、教師の割合は `mix = 1 - p` です。step 0 で 1.0、step T で 0.0 になります。
- `teacher_first=False` のとき、教師の割合は `mix = p` です。step 0 で 0.0、step T で 1.0 になります。

戻り値は float で、0.0 以上 1.0 以下です。

### 2. 難易度順の学習順 `curriculum_order(difficulties)`

入力の難易度を `d_0, d_1, ..., d_{n-1}` とします。戻り値は、`d` の昇順に添字を並べた list です。同じ難易度の添字は元の順序を保ちます（Python の安定ソートを使います）。

例：`[3, 1, 2]` は `[1, 2, 0]` になります。

### 3. 可変容量の幅の列 `capacity_schedule(total_steps, min_width, max_width)`

幅の増分を `span = max_width - min_width` とします。分母を `D = max(T - 1, 1)` とします。step `s`（0 から T-1）の幅は次の式で求めます。

`width(s) = min_width + round(span * s / D)`

四捨五入は整数演算で行います。具体的には `floor((2 * span * s + D) / (2 * D))` を使います。浮動小数点の誤差を避けるため、結果は決定的です。

- 先頭（`s = 0`）は `min_width`、末尾（`s = T - 1`）は `max_width` になります（`T = 1` のときは `min_width` の1要素です）。
- 列は単調非減少です。

例：`capacity_schedule(4, 1, 4)` は `[1, 2, 3, 4]` です。`capacity_schedule(3, 1, 2)` は `[1, 2, 2]` です。

### 4. 損失の混合 `blend_loss(teacher_loss, student_loss, step, total_steps)`

教師優先の割合 `mix = mix_weight(step, total_steps, teacher_first=True)` を使います。

`loss = mix * teacher_loss + (1 - mix) * student_loss`

学習初期は教師の損失が、終盤は生徒の損失が支配的になります。

### 補助操作 `OPS`

`assist_ops_issue_f.py` の `OPS` は次の対応表です。

| 名前 | 関数 | 入力 dict | 出力 dict |
|---|---|---|---|
| `utility_distill_mix` | `run_distill_mix` | `step`, `total_steps`, `teacher_first`（省略時 True） | `{"mix": float}` |
| `utility_capacity_schedule` | `run_capacity_schedule` | `total_steps`, `min_width`, `max_width` | `{"widths": list[int]}` |

## 入力の検査とエラー

- 整数の引数（`step`, `total_steps`, `min_width`, `max_width`）は int である必要があります。bool は int の部分類ですが、拒否します。
- 範囲外の値は `ValueError` になります。エラーメッセージは日本語です。
  - `step` が 0 未満、または `total_steps` より大きいとき。
  - `total_steps` が 1 未満のとき。
  - `min_width` が 1 未満、または `max_width` が `min_width` 未満のとき。
- 損失と難易度は有限な数である必要があります。`nan` と `inf` と bool は拒否します。
- 補助操作では、`params` が dict でないとき `TypeError` を送出します。必須キーが欠けているとき `ValueError`（日本語）を送出します。

## コメント規則

新規に作った関数には、宣言の直前に日本語の JSON 風コメント（責務・処理・引数・戻り値・副作用・エラー・補足）を1行で付けます。内部の説明も日本語です。

## 試験

試験は標準ライブラリの `unittest` で書きます。実行は次のとおりです。

```
cd core/cmd/mods/train
python3 -m unittest test_distill_schedule_v2 test_assist_ops_issue_f -q
python3 -m py_compile distill_schedule_v2.py assist_ops_issue_f.py
```

試験の内訳は次のとおりです。

- `MixWeightTest`（7件）：教師優先の端点と中点、逆向きの割合、戻り値の型と範囲、`total_steps = 1` の境界、step の範囲外、bool の拒否、`total_steps` の不正。
- `CurriculumOrderTest`（5件）：昇順、同順位の安定性、小数と負数、空の拒否、非数・bool・非有限の拒否。
- `CapacityScheduleTest`（7件）：先頭と末尾、整数と単調性、丸めの決定性、同じ幅の列、`total_steps = 1`、`total_steps` の不正、幅の不正。
- `BlendLossTest`（3件）：端点、中点の平均、非有限と数でない値の拒否。
- `AssistOpsIssueFTest`（7件）：OPS の対応表、既定の teacher_first、逆向きの結果、可変容量の結果、dict 以外の `TypeError`、必須キーの欠落、下位関数の `ValueError` の伝播。

合計は29件です。

## 未対応

- 実際の蒸留の学習ループへの組み込みはしません。本書の関数は学習ループから呼ばれていません。学習ループへの接続、教師モデルと生徒モデルの損失の取得、学習率や重みの更新は対象外です。
- カリキュラムの順序を学習データの読み込みに反映することはしません。`curriculum_order` は添字の列を返すだけです。
- 可変容量は幅の列を計算するだけです。モデルの構造を実際に広げる処理は含みません。
- 難易度の算出方法（損失や正解率からの推定）は定義しません。入力は呼び出し側が用意する数値です。
- 教師の割合を step ごとに区切る段階的な切り替え（区分的な割合）は扱いません。線形の割合のみを対象とします。
- 既存の `distill_schedule.py`（段階計画を扱う別の関数）との統合は行いません。両者は別々に残します。
- 補助操作の辞書 `OPS` を実行系の操作一覧へ登録する作業は対象外です。
- 数値の性能（大きな `total_steps` での計算時間）は計測していません。計算は step 数に比例する単純な反復です。
