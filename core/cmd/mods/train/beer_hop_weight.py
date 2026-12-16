# 麦汁の量と目標の苦味から、加えるホップの重さ（グラム）を出す（U5021）。純粋な計算だけを行い、外部への通信・保存・ファイル書き込みは行わない。
# 判断（設計書に値が無いため仮に決めた事項）:
#   - 利用率は 0 より大きく 1 以下の小数（例: 0.3 は 30%）として受け取る。
#   - 苦味の値は IBU（0 より大きい数）、麦汁の量は リットル（0 より大きい数）とする。
#   - 結果は小数第一位（グラム）に四捨五入して返す。
# {"責務":{"module":"麦汁の量・目標の苦味・利用率からホップの重さ（グラム）を求める"},
#  "処理":["_check_number: 数値で、有限かつ条件を満たすか確かめる","beer_hop_weight: 苦味 × 麦汁の量 ÷ 利用率 を求め、小数第一位に丸める"],
#  "補足":"式は 重さ（g）= 苦味 × 麦汁の量 ÷ 利用率 とする。丸めは四捨五入（ROUND_HALF_UP）で行う。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が数値で、有限かつ指定の範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","最小値より大きい（または以上）か確かめる","最大値以下か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"下限","maximum":"上限","include_min":"下限を含むかどうか"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, minimum, maximum, include_min=False):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # NaN や無限大を拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    too_small = value < minimum if include_min else value <= minimum
    if too_small or value > maximum:
        raise ValueError(name + "の範囲が正しくありません")
    return value


# {"責務":{"beer_hop_weight":"麦汁の量と目標の苦味、利用率からホップの重さ（グラム）を小数第一位で求める"},
#  "処理":["苦味・麦汁の量・利用率を確かめる","苦味に麦汁の量を掛け、利用率で割る","小数第一位に四捨五入する"],
#  "引数":{"wort_liters":"麦汁の量（リットル、0 より大きい数）","bitterness_ibu":"目標の苦味（IBU、0 より大きい数）","utilization":"ホップの利用率（0 より大きく 1 以下の小数）"},
#  "戻り値":"加えるホップの重さ（グラム、小数第一位の数値）",
#  "エラー":"各引数が数値でない、有限でない、または範囲外の時は ValueError"}
def beer_hop_weight(wort_liters, bitterness_ibu, utilization):
    _check_number(wort_liters, "麦汁の量", 0, float("inf"))
    _check_number(bitterness_ibu, "苦味", 0, float("inf"))
    # 利用率は 0 で割ることを防ぐため 0 より大きく 1 以下に限る
    _check_number(utilization, "利用率", 0, 1)
    if utilization == 0:
        raise ValueError("利用率は 0 より大きくしてください")

    # 苦味に麦汁の量を掛けて、利用率で割る
    raw = bitterness_ibu * wort_liters / utilization

    # 浮動小数の誤差を避けるため Decimal で小数第一位に四捨五入する
    rounded = Decimal(repr(raw)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
