"""学習データの種類ごとの件数配分を計算する純粋関数を提供するモジュール。

種類ごとの重みから、合計件数が total に一致するように件数を整数で割り当てる。
最大剰余法（Hamilton 法）を使い、比率が重みに近くなるようにする。
"""

import math
from fractions import Fraction
from numbers import Real

# {
#   "責務": "種類ごとの重みに応じて、合計が total に一致する整数の件数を配分する",
#   "処理": "各種類の理想件数 total*w/Σw を厳密分数で求め、床関数で整数部を配り、残りを小数部の大きい順に1件ずつ配る",
#   "引数": {
#     "total": "配分する総件数（1以上の int）",
#     "weights": "種類名から重みへの辞書（各重みは 0 より大きい有限の実数）"
#   },
#   "戻り値": "種類名から件数（int）への辞書。値の合計は total と一致し、キーの順は weights と同じ",
#   "副作用": "なし（入力を変更しない）",
#   "エラー": "total が int でない・1未満、weights が空、重みが実数でない・有限でない・0以下の時は ValueError",
#   "補足": "小数部が同じ種類は weights の挿入順を優先する。浮動小数の誤差を避けるため Fraction で計算する"
# }
def allocate(total, weights):
    # 入力を検証する
    if isinstance(total, bool) or not isinstance(total, int):
        raise ValueError("total は int で指定してください")
    if total <= 0:
        raise ValueError("total は 1 以上で指定してください")
    if not weights:
        raise ValueError("weights が空です")

    # 各重みを検証し、厳密な分数に変換する
    exact = {}
    for name, weight in weights.items():
        if isinstance(weight, bool) or not isinstance(weight, Real):
            raise ValueError(f"重みが実数ではありません: {name!r}")
        if not math.isfinite(weight):
            raise ValueError(f"重みが有限ではありません: {name!r}")
        if weight <= 0:
            raise ValueError(f"重みは 0 より大きくしてください: {name!r}")
        exact[name] = Fraction(weight)

    # 理想件数を厳密に求め、床関数で整数部を配る
    weight_sum = sum(exact.values())
    ideal = {name: Fraction(total) * w / weight_sum for name, w in exact.items()}
    result = {name: math.floor(value) for name, value in ideal.items()}

    # 配り残りを小数部の大きい順に1件ずつ配る（同点は挿入順）
    remainder = total - sum(result.values())
    names = list(ideal)
    # sorted は安定なので、小数部が同じなら挿入順になる
    order = sorted(names, key=lambda name: ideal[name] - result[name], reverse=True)
    for name in order[:remainder]:
        result[name] += 1

    # 挿入順を保ったまま返す
    return {name: result[name] for name in names}
