"""BitNet b1.58 の 3 値量子化を行う純粋関数を提供するモジュール。

標準ライブラリのみを使い、副作用を持たない。
"""

import math

# 三値量子化で取りうる値の下限と上限
_TERNARY_MIN = -1
_TERNARY_MAX = 1


# {
#   "責務": { "quantize_ternary": "重み列を平均絶対値で割り、-1・0・1 の三値に量子化する" },
#   "処理": [
#     "入力が空でないことと、全要素が有限の数値であることを検証する",
#     "平均絶対値 scale を求める（0 の場合は 1.0 とする）",
#     "各要素を scale で割って丸め、-1〜1 に丸め込んで int に変換する"
#   ],
#   "引数": { "weights": "量子化する重みの数値リスト（int または float）" },
#   "戻り値": {
#     "values": "-1・0・1 の int を要素に持つリスト（入力と同じ順序）",
#     "scale": "平均絶対値で求めた倍率（float）"
#   },
#   "副作用": { "なし": "入力リストを変更せず、新しい辞書を返す" },
#   "エラー": {
#     "ValueError": "入力が空、または数値でない・NaN・無限大の要素を含む、または scale が有限でない"
#   },
#   "補足": [
#     "bool は数値として扱わず ValueError とする",
#     "round は Python 標準の偶数丸めを用いる"
#   ]
# }
def quantize_ternary(weights: list[float]) -> dict:
    # 入力が空でないことを確認する
    if len(weights) == 0:
        raise ValueError("weights は空にできません")

    # 全要素が有限の数値であることを確認し、絶対値の合計を求める
    abs_sum = 0.0
    for index, w in enumerate(weights):
        # bool は int の派生型なので、数値として扱わないよう先に弾く
        if isinstance(w, bool) or not isinstance(w, (int, float)):
            raise ValueError(f"weights[{index}] が数値ではありません: {w!r}")
        if math.isnan(w) or math.isinf(w):
            raise ValueError(f"weights[{index}] が NaN または無限大です: {w!r}")
        abs_sum += abs(w)

    # 平均絶対値を求める（要素数は 1 以上が保証されている）
    scale = abs_sum / len(weights)
    # 全部 0 の場合は 0 除算を避けるため 1.0 とする
    if scale == 0.0:
        scale = 1.0
    # 合計が極端に大きい場合は scale が無限大になるため、ここで弾く
    if not math.isfinite(scale):
        raise ValueError("平均絶対値が有限の値になりません")

    # 各要素を scale で割って丸め、-1〜1 に丸め込んだ int にする
    values = []
    for w in weights:
        q = round(w / scale)
        q = max(_TERNARY_MIN, min(_TERNARY_MAX, q))
        values.append(int(q))

    return {"values": values, "scale": float(scale)}
