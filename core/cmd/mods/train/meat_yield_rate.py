# 食肉の歩留まりを求める（U4809）。仕込み前の重さと整形後の重さ（グラム）を受け取り、歩留まり（％）を返す。
# 外部への通信・ファイル書き込み・GPU は使わない純粋な関数。
# 判断（設計書に無い値を仮に決めた）:
#   - 仕込み前は 0 より大きい数値とし、0 以下は ValueError にする。
#   - 整形後は 0 以上の数値とし、負の値は ValueError にする。整形後が仕込み前より重い時も ValueError にする。
#   - 丸めは小数第一位で、四捨五入（ROUND_HALF_UP）とする。
# {"責務":{"module":"仕込み前と整形後の重さから食肉の歩留まり（％）を求める"},
#  "処理":["_check_number: 数値・範囲を確かめる","meat_yield_rate: 整形後が仕込み前より重くないかを確かめ、百を掛けて割り、小数第一位に四捨五入する"],
#  "補足":"判断: 仕込み前は 0 より大きく、整形後は 0 以上で仕込み前以下。丸めは四捨五入で小数第一位。"}
from decimal import Decimal, ROUND_HALF_UP
import math


# {"責務":{"_check_number":"引数が bool でない有限の数値で、指定の範囲内かを確かめる"},
#  "処理":["bool・文字列などの数値でない値を拒否する","NaN と無限大を拒否する","下限または上限の外を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値（None なら上限なし）"},
#  "戻り値":{"float":"確かめた値を浮動小数点数にしたもの"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high=None):
    # bool は int の仲間だが、数量としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数値で指定してください")
    if value < low or (high is not None and value > high):
        raise ValueError(f"{name} の範囲が不正です")
    return float(value)


# {"責務":{"meat_yield_rate":"仕込み前と整形後の重さ（グラム）から歩留まり（％）を求める"},
#  "処理":["仕込み前を 0 より大きい数値として確かめる","整形後を 0 以上の数値として確かめる","整形後が仕込み前より重ければ拒否する","整形後を仕込み前で割り、百を掛ける","小数第一位に四捨五入する"],
#  "引数":{"before_g":"仕込み前の重さ（グラム、0 より大きい）","after_g":"整形後の重さ（グラム、0 以上で仕込み前以下）"},
#  "戻り値":{"float":"歩留まり（％、小数第一位）"},
#  "エラー":"仕込み前が 0 以下、整形後が負または仕込み前より重い、数値でない時は ValueError"}
def meat_yield_rate(before_g, after_g):
    # 仕込み前は 0 で割らないよう、0 より大きいことを求める
    before = _check_number(before_g, "仕込み前", 0)
    if before <= 0:
        raise ValueError("仕込み前は 0 より大きい値で指定してください")
    after = _check_number(after_g, "整形後", 0)
    if after > before:
        raise ValueError("整形後は仕込み前より重くできません")

    # Decimal で計算し、四捨五入の結果が誤差で変わらないようにする
    rate = Decimal(str(after)) / Decimal(str(before)) * Decimal(100)
    rounded = rate.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
