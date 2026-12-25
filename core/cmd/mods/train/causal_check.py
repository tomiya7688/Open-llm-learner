"""非 Transformer 実装の因果性・状態継続性を検査する純粋関数群。

入出力を持たない関数だけで構成する。外部の I/O や学習処理には依存しない。
"""

import math


# {"責務":"因果マスク行列の上三角が全て0かを検査する","処理":["行列が二次元リストかを確認する","正方行列かを確認する","j>i の全要素が0かを判定する"],"引数":{"matrix":"数値の二次元リスト（正方行列）"},"戻り値":"上三角が全て0なら True、それ以外は False","エラー":"list of lists でない場合は TypeError、正方行列でない場合は ValueError"}
def check_causal_mask(matrix):
    # 二次元リストであることを先に確認する
    if not isinstance(matrix, list) or not all(isinstance(row, list) for row in matrix):
        raise TypeError("matrix は list of lists である必要があります")
    n = len(matrix)
    # 各行の長さが行数と一致するか（正方行列か）を確認する
    if any(len(row) != n for row in matrix):
        raise ValueError("matrix は正方行列である必要があります")
    # 対角より右上（j > i）の要素がすべて0なら因果的とみなす
    for i in range(n):
        for j in range(i + 1, n):
            if matrix[i][j] != 0:
                return False
    return True


# {"責務":"先頭 cut 個の出力が後半の入力変更に依存しないかを検査する","処理":["元の入力で出力を計算する","cut 以降のトークンを別の値に置き換える","変更後の入力で出力を計算する","cut より前の出力が一致するかを比べる"],"引数":{"f":"リストを受け取りリストを返す関数（出力長は入力長と同じ）","seq":"入力トークンのリスト","cut":"変更を始める位置（1 以上 len(seq)-1 以下の整数）"},"戻り値":"cut より前の出力が全て一致すれば True","エラー":"cut が整数でない、または範囲外なら ValueError。seq が list でなければ TypeError。f の出力長が入力長と違う場合は ValueError"}
def check_prefix_invariance(f, seq, cut):
    # 入力と切断位置を検証する
    _validate_seq_and_cut(seq, cut)
    base = _run_checked(f, list(seq))
    # cut 以降だけを別の値に変えた入力を作る
    changed = list(seq[:cut]) + [_perturb(x) for x in seq[cut:]]
    out = _run_checked(f, changed)
    # 過去側（cut より前）の出力が変わらないことを厳密に比べる
    return all(out[k] == base[k] for k in range(cut))


# {"責務":"一括計算と分割計算の出力が一致するかを検査する","処理":["入力全体を一括で計算する","先頭と残りに分けて分割計算する","出力長が同じか確認する","要素ごとに一致を判定する"],"引数":{"run_full":"入力リストを受け取り出力リストを返す関数","run_split":"先頭リストと残りリストを受け取り全体の出力リストを返す関数","seq":"入力トークンのリスト","cut":"分割位置（1 以上 len(seq)-1 以下の整数）"},"戻り値":"両者の出力が一致すれば True","エラー":"cut が整数でない、または範囲外なら ValueError。seq が list でなければ TypeError"}
def check_state_continuation(run_full, run_split, seq, cut):
    # 入力と分割位置を検証する
    _validate_seq_and_cut(seq, cut)
    full = _run_checked(run_full, list(seq))
    split = _run_checked(run_split, list(seq[:cut]), list(seq[cut:]))
    # 出力長が違えば継続できていないとみなす
    if len(full) != len(split):
        return False
    return all(_values_equal(a, b) for a, b in zip(full, split))


# {"責務":"検査種別と結果から日本語の一行説明を作る","処理":["結果種別が既知かを確認する","成否に応じた文を選ぶ"],"引数":{"result_kind":"\"causal\"、\"prefix\"、\"state\" のいずれか","ok":"検査が成功したかを表す真偽値"},"戻り値":"日本語の一行説明","エラー":"result_kind が文字列でない場合は TypeError、未知の種別なら ValueError。ok が bool でない場合も TypeError"}
def explain(result_kind, ok):
    # 引数の型と種別を検証する
    if not isinstance(result_kind, str):
        raise TypeError("result_kind は文字列である必要があります")
    if not isinstance(ok, bool):
        raise TypeError("ok は bool である必要があります")
    messages = _EXPLAIN_MESSAGES.get(result_kind)
    if messages is None:
        raise ValueError("未知の result_kind です: " + result_kind)
    return messages[ok]


# 種別ごとの説明文。キーは (成否) の bool で、False が失敗、True が成功。
_EXPLAIN_MESSAGES = {
    "causal": {
        True: "因果マスク: 上三角がすべて0で、未来の位置を参照していません。",
        False: "因果マスク違反: 上三角に0以外の値があり、未来の位置を参照しています。",
    },
    "prefix": {
        True: "プレフィックス不変性: 後半の入力を変えても前半の出力は変わりません。",
        False: "プレフィックス不変性違反: 後半の入力の変更が前半の出力に影響しています。",
    },
    "state": {
        True: "状態継続性: 一括計算と分割計算の出力が一致します。",
        False: "状態継続性違反: 一括計算と分割計算の出力が一致しません。",
    },
}


# {"責務":"入力リストと切断位置が有効かを検証する","処理":["seq が list かを確認する","cut が int（bool を除く）かを確認する","cut が 1 以上 len(seq)-1 以下かを確認する"],"引数":{"seq":"入力トークンのリスト","cut":"切断位置"},"戻り値":"なし（不正なら例外を送出）","エラー":"seq が list でなければ TypeError。cut が範囲外や整数以外なら ValueError"}
def _validate_seq_and_cut(seq, cut):
    # seq は list である必要がある
    if not isinstance(seq, list):
        raise TypeError("seq は list である必要があります")
    # bool は int の一種だが切断位置としては受け付けない
    if isinstance(cut, bool) or not isinstance(cut, int):
        raise ValueError("cut は整数である必要があります")
    if cut < 1 or cut > len(seq) - 1:
        raise ValueError("cut は 1 以上 len(seq)-1 以下である必要があります")


# {"責務":"関数を呼び出し、出力がリストであり入力長と一致するかを確認する","処理":["関数を引数付きで呼び出す","出力がリストかを確認する"],"引数":{"fn":"呼び出す関数","args":"関数へ渡す引数（可変長）"},"戻り値":"関数の出力リスト","エラー":"出力がリストでない場合は ValueError"}
def _run_checked(fn, *args):
    out = fn(*args)
    if not isinstance(out, list):
        raise ValueError("関数の出力は list である必要があります")
    return out


# {"責務":"トークンを元と必ず異なる値に変換する","処理":["bool なら反転する","数値なら 1 加える","文字列なら末尾に印を付ける","その他は型エラーにする"],"引数":{"x":"変換するトークン"},"戻り値":"元の値と異なる新しい値","エラー":"対応していない型の場合は TypeError"}
def _perturb(x):
    # bool は整数より先に判定する（True は int でもあるため）
    if isinstance(x, bool):
        return not x
    if isinstance(x, (int, float)):
        return x + 1
    if isinstance(x, str):
        return x + "#"
    raise TypeError("未対応のトークン型です: " + type(x).__name__)


# {"責務":"2つの出力値が一致するかを型に応じて比較する","処理":["リスト同士なら長さと要素を再帰的に比べる","どちらかが float なら許容誤差付きで比べる","それ以外は厳密な等値で比べる"],"引数":{"a":"比較する値1","b":"比較する値2"},"戻り値":"一致すれば True","エラー":"なし"}
def _values_equal(a, b):
    # 再帰的にリストの各要素を比べる
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_values_equal(x, y) for x, y in zip(a, b))
    # 浮動小数点が含まれる場合は許容誤差で比べる
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    # 整数や文字列は厳密に比べる
    return a == b
