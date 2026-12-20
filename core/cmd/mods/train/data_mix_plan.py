"""データ配分の計画（設計書 17.6 データ配分・R06）。

重みに比例して件数を配り、合計が total に一致するよう最大剰余法で調整する。
既存の data_mix.allocate とは別の API であり、こちらは独立して使う。
"""

from fractions import Fraction
import math


# {
#   "責務": {"plan_data_mix": "重みに比例した件数配分を最大剰余法で求める"},
#   "処理": [
#     "重みと total を検証する",
#     "各重みの比率に応じた理想件数を Fraction で厳密に計算する",
#     "理想件数の床を仮配分し、残り件数を剰余の大きい順に 1 件ずつ配る",
#     "剰余が同じなら重みの大きい方、それも同じなら名前の昇順を優先する",
#     "キーの昇順に並べた dict を返す"
#   ],
#   "引数": {
#     "weights": "名前から重みへの dict。重みは 0 以上の有限な数（int または float）",
#     "total": "配分する総件数。0 以上の int（bool 不可）"
#   },
#   "戻り値": {"dict[str, int]": "名前から件数への dict。件数の合計は total と一致し、キーは昇順"},
#   "副作用": {},
#   "エラー": {
#     "TypeError": "weights が dict でない、重みが int/float 以外（bool 含む）、total が int 以外（bool 含む）",
#     "ValueError": "重みが負・nan・無限大、重みの合計が 0、total が負"
#   },
#   "補足": [
#     "重みは Fraction に変換して計算するため、浮動小数の誤差で剰余の比較が揺れない",
#     "重みが 0 の名前も結果に含め、件数は 0 になる",
#     "空の dict は重みの合計が 0 とみなし ValueError になる"
#   ]
# }
def plan_data_mix(weights: dict[str, float], total: int) -> dict[str, int]:
    # weights の型を確認する
    if not isinstance(weights, dict):
        raise TypeError("weights は dict で指定してください")

    # total の型と範囲を確認する（bool は int の部分型なので先に除外する）
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if total < 0:
        raise ValueError("total は 0 以上で指定してください")

    # 各重みを検証し、厳密な分数に変換する
    exact = {}
    for name in weights:
        weight = weights[name]
        if isinstance(weight, bool) or not isinstance(weight, (int, float)):
            raise TypeError(f"重み {name!r} は int か float で指定してください")
        if math.isnan(weight) or math.isinf(weight):
            raise ValueError(f"重み {name!r} は有限な数で指定してください")
        if weight < 0:
            raise ValueError(f"重み {name!r} は 0 以上で指定してください")
        exact[name] = Fraction(weight)

    # 重みの合計が 0 なら配分できないので拒否する（空の dict もここに含まれる）
    weight_sum = sum(exact.values(), Fraction(0))
    if weight_sum == 0:
        raise ValueError("重みの合計が 0 のため配分できません")

    # 理想件数（total × 重み ÷ 合計）の床を仮配分し、剰余を求める
    counts = {}
    remainders = []
    for name in exact:
        quota = Fraction(total) * exact[name] / weight_sum
        floor_value = math.floor(quota)
        counts[name] = floor_value
        remainders.append((quota - floor_value, exact[name], name))

    # 床の合計から不足分を求める（不足は必ず名前の数未満になる）
    shortfall = total - sum(counts.values())

    # 剰余の大きい順、同じなら重みの大きい順、さらに名前の昇順で並べ、先頭から 1 件ずつ加算する
    remainders.sort(key=lambda item: (-item[0], -item[1], item[2]))
    for index in range(shortfall):
        counts[remainders[index][2]] += 1

    # キーの昇順に並べ直して返す
    return {name: counts[name] for name in sorted(counts)}
