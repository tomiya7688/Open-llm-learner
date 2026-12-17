# 判断: 配分の総数は、要求された総数と利用できる件数の合計のうち小さい方とする。
# 判断: 言語ごとの配分は件数に比例させ、端数は小数部の大きい言語から 1 件ずつ配る（同じ端数の時は言語名の順）。
# 判断: 言語ごとの最小件数は floor(総数 × 最小割合) とし、利用できる件数までに抑える。
# 判断: 最小件数の合計が配分の総数を超える時は ValueError とする。
# 判断: 件数が 0 の言語は配分しない。
# 判断: 最小件数に届かない言語は、最小件数を超えている言語の超過分から減らして補う（超過分の大きい言語から取る）。

import math

# {
#   "責務": {"language_mix_plan": "言語ごとの利用可能な件数から、学習に使う件数の配分を決める"},
#   "処理": ["型と値の範囲を検査する", "件数が 0 の言語を除く", "総数を利用可能な件数に抑える", "件数に比例して整数で配分する", "最小件数に届かない言語を、超過分の大きい言語から補う"],
#   "引数": {
#     "counts": "言語名から利用できる件数（0 以上の整数）への辞書",
#     "total": "学習に使いたい総数（0 以上の整数）",
#     "min_ratio": "言語ごとの最小割合（0 以上 1 以下の数）"
#   },
#   "戻り値": {
#     "plan": "言語名から配分する件数への辞書（counts の全ての言語をキーに持つ）",
#     "requested": "要求された総数",
#     "allocated": "実際に配分した総数",
#     "min_per_language": "言語ごとの最小件数"
#   },
#   "エラー": {
#     "TypeError": "型が違う（bool を含む）",
#     "ValueError": "NaN・無限大・範囲外の値、または最小件数の合計が総数を超える"
#   },
#   "補足": ["配分の総数が利用できる件数より少ない時は、その総数に抑える"]
# }
def language_mix_plan(counts, total, min_ratio):
    # 件数の辞書の型を検査する
    if not isinstance(counts, dict):
        raise TypeError("counts は辞書である必要があります")
    for name, value in counts.items():
        # bool は整数として扱わず拒否する
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"counts[{name!r}] は整数である必要があります")
        if value < 0:
            raise ValueError(f"counts[{name!r}] は 0 以上である必要があります")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は整数である必要があります")
    if total < 0:
        raise ValueError("total は 0 以上である必要があります")
    if isinstance(min_ratio, bool) or not isinstance(min_ratio, (int, float)):
        raise TypeError("min_ratio は数である必要があります")
    # NaN と無限大は拒否する
    if math.isnan(min_ratio) or math.isinf(min_ratio):
        raise ValueError("min_ratio は有限の数である必要があります")
    if not 0 <= min_ratio <= 1:
        raise ValueError("min_ratio は 0 以上 1 以下である必要があります")

    # 配分の結果の初期値（件数 0 の言語は 0 のまま）
    plan = {name: 0 for name in counts}
    # 件数が 1 以上の言語を名前の順に並べる（同じ結果を得るため）
    active = sorted(name for name, value in counts.items() if value > 0)
    sum_counts = sum(counts[name] for name in active)
    # 総数は利用できる件数までに抑える
    allocated = min(total, sum_counts)
    if allocated == 0:
        return {"plan": plan, "requested": total, "allocated": 0, "min_per_language": 0}

    # 言語ごとの最小件数（利用できる件数を超えない）
    min_count = math.floor(allocated * min_ratio)
    need = {name: min(min_count, counts[name]) for name in active}
    if sum(need.values()) > allocated:
        raise ValueError("最小件数の合計が配分の総数を超えています。min_ratio を下げてください")

    # 件数に比例した整数の配分（最大剰余法）
    base = {}
    remainders = {}
    for name in active:
        product = allocated * counts[name]
        base[name] = product // sum_counts
        remainders[name] = product % sum_counts
    # 端数の配分を余りの大きい順に 1 件ずつ配る
    left = allocated - sum(base.values())
    for name in sorted(active, key=lambda n: (-remainders[n], n))[:left]:
        base[name] += 1

    # 最小件数に届かない言語を先に満たす
    deficit = 0
    for name in active:
        if base[name] < need[name]:
            deficit += need[name] - base[name]
            base[name] = need[name]

    # 不足分を、最小件数を超えている言語の超過分から大きい順に取る
    for name in sorted(active, key=lambda n: (-(base[n] - need[n]), n)):
        if deficit == 0:
            break
        surplus = base[name] - need[name]
        if surplus <= 0:
            break
        take = min(surplus, deficit)
        base[name] -= take
        deficit -= take

    for name in active:
        plan[name] = base[name]
    return {
        "plan": plan,
        "requested": total,
        "allocated": allocated,
        "min_per_language": min_count,
    }
