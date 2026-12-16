# 染液の量（U4816）。布の重さと浴比から、染液の量をリットルで求める。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"布の重さと浴比から染液の量をリットルで求める"},
#  "処理":["_check_number: 数値・有限・下限を確かめる","_round_half_up_one_decimal: 小数第一位に四捨五入する","dye_bath_volume: 布の重さ（グラム）に浴比を掛け、リットルに直す"],
#  "補足":"水と染液の比重は 1 とみなす（1 グラム = 1 ミリリットル）。浴比は布一に対する液の倍率（1:20 なら 20）。"}
import math
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction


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


# {"責務":{"dye_bath_volume":"布の重さと浴比から染液の量（リットル）を求める"},
#  "処理":["布の重さが 0 以上の有限の数値か確かめる","浴比が 0 より大きい有限の数値か確かめる","布の重さに浴比を掛けてグラムにする","1000 で割ってリットルに直し、小数第一位に丸める"],
#  "引数":{"fabric_g":"布の重さ（グラム）","bath_ratio":"浴比（布一に対する液の倍率）"},
#  "戻り値":{"float":"染液の量（リットル、小数第一位）"},
#  "エラー":"布の重さが負、浴比が 0 以下、または数値でない・有限でない時は ValueError"}
def dye_bath_volume(fabric_g, bath_ratio):
    fabric = _check_number("布の重さ", fabric_g, 0)
    ratio = _check_number("浴比", bath_ratio, 0)
    # 浴比は 0 より大きくないと染液が無くなるので拒否する
    if ratio <= 0:
        raise ValueError("浴比は 0 より大きくしてください")

    # 1 グラムの水を 1 ミリリットルとみなし、リットルに直す
    liters = fabric * ratio / 1000
    return _round_half_up_one_decimal(liters)
