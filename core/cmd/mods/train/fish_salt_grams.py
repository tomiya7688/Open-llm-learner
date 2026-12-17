# 切り身の重さと塩の割合から、塩振りに使う塩の量（グラム）を出す（U5501）。引数の重さ（グラム）と割合（パーセント）から塩の量を返す。
# 外部への通信・保存は行わない。
# 判断: 四捨五入は小数第一位の half-up（0.25 は 0.3 になる）とし、戻り値は小数第一位までの float にする。
# {"責務":{"module":"魚の重さと塩の割合から、塩振りに使う塩の量を求める"},
#  "処理":["_check_number: 数値・有限・範囲を確かめる","fish_salt_grams: 重さ × 割合 ÷ 100 を小数第一位に四捨五入する"],
#  "補足":"浮動小数の誤差を避けるため、値を文字列にしてから Decimal で計算する。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が数値で有限かつ範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","low 以上 high 以下か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"許す最小値（含む）","high":"許す最大値（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan と無限大は計算できないので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or value > high:
        raise ValueError(name + "は" + str(low) + "以上" + str(high) + "以下にしてください")
    return value


# {"責務":{"fish_salt_grams":"魚の重さと塩の割合から、塩振りに使う塩の量（グラム）を求める"},
#  "処理":["重さと割合を範囲内か確かめる","重さ × 割合 ÷ 100 を Decimal で求める","小数第一位に half-up で四捨五入する","float にして返す"],
#  "引数":{"weight_g":"魚の重さ（グラム、50〜5000）","salt_percent":"塩の割合（パーセント、0.5〜3.0）"},
#  "戻り値":{"grams":"塩の量（グラム、小数第一位までの float）"},
#  "副作用":"なし",
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def fish_salt_grams(weight_g, salt_percent):
    _check_number(weight_g, "魚の重さ", 50, 5000)
    _check_number(salt_percent, "塩の割合", 0.5, 3.0)

    # 文字列から Decimal を作り、2 進の誤差を入れずに計算する
    value = Decimal(str(weight_g)) * Decimal(str(salt_percent)) / Decimal(100)

    # 小数第一位に四捨五入する（0.05 は切り上げる）
    rounded = value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
