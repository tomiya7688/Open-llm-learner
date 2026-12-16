# 餅米の水の量（U4818）。餅米の重さと浸水の割合から、水の量をリットルで求める。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"餅米の重さと浸水の割合から水の量をリットルで求める"},
#  "処理":["_check_number: 数値・有限・下限を確かめる","_round_half_up_one_decimal: 小数第一位に四捨五入する","mochi_water_ratio: 重さ（キログラム）に割合を掛け、小数第一位に丸める"],
#  "補足":"水の比重は 1 とみなす（1 キログラム = 1 リットル）。割合は 0 以上 2 以下とし、それ以外は拒否する（仮の決め。浸水の目安は餅米の重さの一倍前後）。"}
import math
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

# 浸水の割合として許す上限と下限（仮の決め）
_RATIO_MIN = 0
_RATIO_MAX = 2


# {"責務":{"_check_number":"値が有限の数値で、下限を満たすかを確かめる"},
#  "処理":["bool と数値以外を拒否する","inf と nan を拒否する","下限より小さい値を拒否する","10 進の文字列から分数を作り、丸めの誤差を避ける"],
#  "引数":{"name":"エラー文に出す項目名","value":"確かめる値","minimum":"許す最小値"},
#  "戻り値":{"Fraction":"確かめた値を正確に表した分数"},
#  "エラー":"数値でない、有限でない、または最小値より小さい時は ValueError"}
def _check_number(name, value, minimum):
    # bool は数値として扱わない（True を 1 と見なさない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return Fraction(str(value))


# {"責務":{"_round_half_up_one_decimal":"分数を小数第一位に四捨五入して浮動小数点数にする"},
#  "処理":["分数を 10 進数にする","小数第一位を四捨五入（0.5 は切り上げ）する"],
#  "引数":{"value":"丸める分数"},
#  "戻り値":{"float":"小数第一位に丸めた値"},
#  "エラー":"なし"}
def _round_half_up_one_decimal(value):
    decimal_value = Decimal(value.numerator) / Decimal(value.denominator)
    return float(decimal_value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# {"責務":{"mochi_water_ratio":"餅米の重さと浸水の割合から水の量（リットル）を求める"},
#  "処理":["重さが 0 以上の有限の数値か確かめる","割合が 0 以上 2 以下の有限の数値か確かめる","重さに割合を掛けて小数第一位に丸める"],
#  "引数":{"weight_kg":"餅米の重さ（キログラム）","soak_ratio":"浸水の割合（餅米の重さに対する水の倍率）"},
#  "戻り値":{"float":"水の量（リットル、小数第一位）"},
#  "エラー":"重さが負、割合が 0〜2 の外、または数値でない・有限でない時は ValueError"}
def mochi_water_ratio(weight_kg, soak_ratio):
    weight = _check_number("餅米の重さ", weight_kg, 0)
    ratio = _check_number("浸水の割合", soak_ratio, _RATIO_MIN)
    if ratio > _RATIO_MAX:
        raise ValueError(f"浸水の割合は {_RATIO_MIN} 以上 {_RATIO_MAX} 以下で指定してください")

    return _round_half_up_one_decimal(weight * ratio)
