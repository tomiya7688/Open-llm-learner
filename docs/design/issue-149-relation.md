# Issue #149 関係演算と関係の推定

## 要約

この設計書は、Issue #149「学習可能な関係演算子と関係の発見」のうち、標準ライブラリだけで動く純粋な計算部分を定めます。
対象は、行列によるベクトルの変換（適用）、行列の積（合成）、入出力の組の平均差からの関係（オフセット）の推定の三つです。
三つの計算は `core/cmd/mods/train/issue149_relation.py` に置き、要求の辞書から呼べる op は `core/cmd/mods/train/assist_ops_issue_s.py` に置きます。
試験は `test_issue149_relation.py` と `test_assist_ops_issue_s.py` で行います。
関係の意味づけと、学習による行列の獲得は行いません。これらは「未対応」に記します。

## 目的

Issue #149 は、ベクトルの間の関係を、演算子として表し、データから見つけることを求めています。
本作業では、その土台として次の三点を確かめられる状態にします。

- 関係を行列として表し、入力ベクトルに適用できること。
- 二つの関係を合成しても、結合の順序によって結果が変わらないこと（結合則）。
- 入出力の組から、一定のずれ（オフセット）を平均として推定し、そのずれの大きさを報告できること。

この段階では、学習で行列を育てることや、関係が何を意味するかを解釈することは目的に含みません。

## 対象（Issue #149）

- 対象の Issue は #149 です。
- 対象の関数は次の四つです。
  - `relation_apply`：行列とベクトルの積を求めます。
  - `compose`：二つの行列の積を求めます。
  - `discover_relations`：入出力の組から平均差（オフセット）と平均誤差を求めます。
  - 内部の検査関数 `_finite_vector` と `_finite_matrix`：有限な数であることと、形が正しいことを確かめます。
- 対象の op は次の二つです。
  - `utility_relation_apply`：`{"vec", "matrix"}` を受け取り、`{"output"}` を返します。
  - `utility_relation_discover`：`{"pairs"}` を受け取り、`{"relations"}` を返します。
- 対象外は、学習のループ、資源の確保、ファイルの読み書き、通信です。

## 仕様（式）

### 記号

- ベクトル `v` は有限な実数の列で、長さを `n` とします。
- 行列 `M` は行の列で、`m` 行、各行は `n` 個の要素を持ちます。
- 組 `(a, b)` は同じ次元 `d` のベクトルの対です。

### 適用 `relation_apply(vec, matrix)`

出力 `y` は次の式で求めます。

    y_i = sum_{j=1..n} M_{i,j} * v_j     (i = 1..m)

- 各行の長さが `len(vec)` と一致しない時は `ValueError` にします。
- 行を持たない行列を渡した時は、空の列を返します。
- 数でない要素（真偽値を含む）と、無限大や nan を含む要素は `ValueError` にします。

回転の例として、次の行列 `R` は、ベクトル `(1, 0)` を `(0, 1)` に移します。

    R = [[0, -1], [1, 0]],   R (1, 0)^T = (0, 1)^T

### 合成 `compose(m1, m2)`

積 `C = m1 · m2` は次の式で求めます。

    C_{i,j} = sum_{k=1..p} A_{i,k} * B_{k,j}

- `A` は `m1`（`r` 行 `p` 列）、`B` は `m2`（`p` 行 `c` 列）です。
- `m1` の各行の長さが `m2` の行数と一致しない時は `ValueError` にします。
- `m2` の行の長さが揃っていない時は `ValueError` にします。
- 積は結合則 `(AB)C = A(BC)` を満たします。試験では小さな例でこれを確かめます。

### 関係の推定 `discover_relations(pairs, tol)`

組の列 `(a_k, b_k)`（`k = 1..N`）から、差 `e_k = b_k - a_k` を求めます。

    offset_j = (1/N) * sum_{k=1..N} e_{k,j}     (j = 1..d)
    mean_error = (1/N) * sum_{k=1..N} || e_k - offset ||_2

- `offset` は次元ごとの平均差です。
- `mean_error` は、各組の差と `offset` のずれのユークリッド距離の平均です。
- 全ての組の差が同じ時、`mean_error` は 0 になります。
- 組が空の時、組の次元が `a` と `b` で違う時、組の次元が揃っていない時は `ValueError` にします。
- `tol` は 0 以上の有限な数である必要があります。負の値は `ValueError` にします。

戻り値は、次の形の一要素の列です。

    [{"offset": [...], "mean_error": float}]

`tol` は判定には使いません。`mean_error <= tol` の時も、一要素の列を返します。判定は呼び出し側が行います。

### 要求の形（op）

- `utility_relation_apply` の要求は `{"vec": 数の列, "matrix": 行の列}` です。
- `utility_relation_discover` の要求は `{"pairs": [[a_vec, b_vec], ...]}` です。
- 要求が辞書でない時は `TypeError` にします。
- 必要な項目が無い時、組が二要素でない時、値の形が誤っている時は `ValueError` にし、メッセージは日本語にします。

## 試験

試験は標準ライブラリの `unittest` で行います。実行は次のコマンドです。

    cd core/cmd/mods/train && python3 -m unittest test_issue149_relation test_assist_ops_issue_s -q

### `test_issue149_relation.py`（関係演算の試験）

- 適用：単位行列で入力が変わらないこと、90 度の回転で `(1, 0)` が `(0, 1)` になること、回転を二回で 180 度になること、出力の長さが行数と一致すること、空の行列で空の列になること。
- 適用の誤り：行の長さが違う時、数でない要素の時、無限大の時に `ValueError` になること。
- 合成：小さな例で結合則が成り立つこと、既知の積の値、積の形（行数と列数）、内側の次元が合わない時と行の長さが揃わない時の `ValueError`。
- 推定：定数のずれで `offset` が差と一致すること、全ての差が同じ時に `mean_error` が 0 になること、差がばらつく時に `mean_error` が正になること。
- 推定の誤り：空の組、次元が違う組、負の `tol` で `ValueError` になること。
- 結果の形：一要素の列で、鍵が `offset` と `mean_error` の二つだけであること。

### `test_assist_ops_issue_s.py`（op の試験）

- `OPS` に二つの op が登録されていること。
- `utility_relation_apply` の単位行列と回転の出力。
- `utility_relation_discover` の定数のずれの出力。
- 要求が辞書でない時の `TypeError`。
- 必要な項目（`vec`、`matrix`、`pairs`）が無い時と、組の形が誤っている時の `ValueError`。
- `OPS` 経由で形の誤りが `ValueError` になること。

### 確認の方法

- 試験の全件が通ること。
- `python3 -m py_compile issue149_relation.py assist_ops_issue_s.py` が成功すること。
- 試験の件数は、関係演算が 18 件以上、op が 6 件以上です。

## 未対応

次の内容は、本作業では対応しません。

- 関係の意味づけ：行列やオフセットが何を表すか（たとえば「より大きい」「反対」など）を解釈する処理は行いません。
- 学習による行列の獲得：入出力の組から行列そのものを学習する処理は行いません。本作業のオフセット推定は、平均差だけを求めます。
- 関係の発見の一般化：非線形な関係、複数の関係の同時推定、関係の候補の探索は行いません。
- 数値の安定化：非常に大きな値や小さな値に対する丸めの扱いは、標準の浮動小数点の範囲に任せます。
- 入出力の表現：テキストや画像からベクトルを作る処理は含みません。入力はすでに数の列であることを前提にします。
- 学習の資源：GPU や共有キューは使わず、計算は純粋な Python の関数だけで行います。

## 変更の範囲

- 新規作成は次の五つだけです。
  - `core/cmd/mods/train/issue149_relation.py`
  - `core/cmd/mods/train/test_issue149_relation.py`
  - `core/cmd/mods/train/assist_ops_issue_s.py`
  - `core/cmd/mods/train/test_assist_ops_issue_s.py`
  - `docs/design/issue-149-relation.md`
- 既存のファイルは変更しません。目次やリンクの追加は、別の作業として行います。
