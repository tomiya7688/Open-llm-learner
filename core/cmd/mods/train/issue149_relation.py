# Issue #149 の関係演算（線形の関係の適用・合成・平均差からの関係推定）を標準ライブラリだけで行う純粋な関数群。
# 学習の状態や資源には触れず、引数から戻り値を作るだけにする。


import math


# {"責務":"ベクトルが有限な浮動小数点数の列であることを検査し、float の列にして返す","処理":["列か確かめる","各要素を float にする","nan や無限大を ValueError にする"],"引数":{"vec":"検査するベクトル","名前":"エラー文に使う項目名"},"戻り値":"float の新しい列","副作用":"なし","エラー":"列でない、または有限でない要素がある時は ValueError"}
def _finite_vector(vec, name):
    # 列でない値は受け付けない（文字列などを誤って数として扱わないため）
    if not isinstance(vec, (list, tuple)):
        raise ValueError(f"{name} は列で指定してください")
    result = []
    for x in vec:
        # 真偽値は数として扱わない
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise ValueError(f"{name} の要素は数で指定してください")
        value = float(x)
        if not math.isfinite(value):
            raise ValueError(f"{name} の要素は有限な数で指定してください")
        result.append(value)
    return result


# {"責務":"行列の形を検査し、各行が float の列であることを確かめて返す","処理":["行列が列か確かめる","各行が列か確かめる","各行の要素を有限な float にする"],"引数":{"matrix":"検査する行列（行の列）","名前":"エラー文に使う項目名"},"戻り値":"float の行の列","副作用":"なし","エラー":"行列の形が正しくない時は ValueError"}
def _finite_matrix(matrix, name):
    if not isinstance(matrix, (list, tuple)):
        raise ValueError(f"{name} は行の列で指定してください")
    return [_finite_vector(row, f"{name} の行") for row in matrix]


# {"責務":"行列とベクトルの積を求める（出力は matrix・vec）","処理":["vec と matrix の要素を検査する","各行と vec の内積を求める","行ごとの結果を列にして返す"],"引数":{"vec":"入力のベクトル（有限な数の列）","matrix":"行の列。各行は len(vec) 個の要素を持つ"},"戻り値":"長さ len(matrix) の float の列","副作用":"なし","エラー":"行の長さが len(vec) と違う、または数でない時は ValueError"}
def relation_apply(vec, matrix):
    v = _finite_vector(vec, "vec")
    m = _finite_matrix(matrix, "matrix")
    output = []
    for index, row in enumerate(m):
        # 行の長さが入力と合わない時は、どの行かを示して止める
        if len(row) != len(v):
            raise ValueError(
                f"matrix の {index} 行目の長さ {len(row)} が vec の長さ {len(v)} と一致しません"
            )
        output.append(sum(r * x for r, x in zip(row, v)))
    return output


# {"責務":"二つの行列の積 m1·m2 を求める","処理":["両方の行列の形を検査する","m1 の列数と m2 の行数が一致するか確かめる","内積の和で積の各要素を求める"],"引数":{"m1":"左の行列（行の列）","m2":"右の行列（行の列）。行数は m1 の各行の長さと一致する"},"戻り値":"行数が m1、列数が m2 の float の行列","副作用":"なし","エラー":"内側の次元が一致しない、または行の長さが揃わない時は ValueError"}
def compose(m1, m2):
    a = _finite_matrix(m1, "m1")
    b = _finite_matrix(m2, "m2")
    inner = len(b)
    # m1 の全ての行が m2 の行数と同じ長さでなければならない
    for index, row in enumerate(a):
        if len(row) != inner:
            raise ValueError(
                f"m1 の {index} 行目の長さ {len(row)} が m2 の行数 {inner} と一致しません"
            )
    cols = len(b[0]) if b else 0
    # m2 の全ての行は同じ長さでなければならない
    for index, row in enumerate(b):
        if len(row) != cols:
            raise ValueError(f"m2 の {index} 行目の長さが他の行と揃っていません")
    result = []
    for row in a:
        out_row = []
        for j in range(cols):
            out_row.append(sum(row[k] * b[k][j] for k in range(inner)))
        result.append(out_row)
    return result


# {"責務":"(入力, 出力) の組から、平均の差としての一つの関係（オフセット）を推定する","処理":["組が空でないか確かめる","各組の二つのベクトルの次元が同じか確かめる","差（b - a）の次元ごとの平均を offset とする","各組の差と offset のずれの平均の長さを mean_error とする"],"引数":{"pairs":"(a_vec, b_vec) の組の列。各組の次元は同じ","tol":"許容誤差。0 以上の数。判定には使わず、結果の dict は一つだけ返す"},"戻り値":"[{\"offset\": 次元ごとの平均差, \"mean_error\": 平均の誤差}] の一要素の列","副作用":"なし","エラー":"組が空、次元が合わない、または tol が負の時は ValueError"}
def discover_relations(pairs, tol=1e-6):
    if isinstance(tol, bool) or not isinstance(tol, (int, float)) or not math.isfinite(tol) or tol < 0:
        raise ValueError("tol は 0 以上の有限な数で指定してください")
    if not isinstance(pairs, (list, tuple)) or len(pairs) == 0:
        raise ValueError("pairs は一つ以上の組の列で指定してください")
    checked = []
    for index, pair in enumerate(pairs):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError(f"pairs の {index} 番目は (a_vec, b_vec) の二要素で指定してください")
        a = _finite_vector(pair[0], f"pairs の {index} 番目の a_vec")
        b = _finite_vector(pair[1], f"pairs の {index} 番目の b_vec")
        if len(a) != len(b):
            raise ValueError(f"pairs の {index} 番目の a_vec と b_vec の次元が一致しません")
        checked.append((a, b))
    dim = len(checked[0][0])
    for index, (a, _) in enumerate(checked):
        if len(a) != dim:
            raise ValueError(f"pairs の {index} 番目の次元が先頭の組と一致しません")
    # 各組の差（b - a）を求める
    diffs = [[bi - ai for ai, bi in zip(a, b)] for a, b in checked]
    n = len(diffs)
    # 次元ごとの平均を offset とする
    offset = [sum(d[j] for d in diffs) / n for j in range(dim)]
    # 各組の差と offset のずれの長さ（ユークリッド距離）の平均を求める
    errors = []
    for d in diffs:
        sq = sum((d[j] - offset[j]) ** 2 for j in range(dim))
        errors.append(math.sqrt(sq))
    mean_error = sum(errors) / n
    return [{"offset": offset, "mean_error": mean_error}]
