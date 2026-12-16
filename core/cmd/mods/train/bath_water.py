# 湯船のお湯の量（U4616）。縦・横・湯の深さ（cm）から、お湯の量（リットル、整数）を求める。
# 外部への通信・保存は行わない。
# {"責務":{"module":"湯船の縦・横・湯の深さ（cm）からお湯の量（リットル、整数）を求める"},
#  "処理":["_exact_positive: 数値・有限・0 より大きいかを確かめ、正確な有理数に直す","bath_water_liters: 縦×横×深さを千で割り、四捨五入する"],
#  "補足":"1 リットルは 1000 立方センチメートルとする。丸めは四捨五入（0.5 は切り上げ）。"}
import math
from fractions import Fraction


# {"責務":{"_exact_positive":"値が数値で有限かつ 0 より大きいことを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","0 以下を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"Fraction":"確かめた値を正確な有理数にしたもの"},
#  "エラー":"数値でない、有限でない、または 0 以下の時は ValueError"}
def _exact_positive(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return Fraction(repr(value))


# {"責務":{"bath_water_liters":"湯船の縦・横・湯の深さ（cm）からお湯の量を求め、リットルの整数で返す"},
#  "処理":["3 つの寸法を正の有限数として確かめる","縦×横×深さを正確に掛ける","1000 で割って四捨五入する"],
#  "引数":{"length_cm":"湯船の縦（cm、正の数）","width_cm":"湯船の横（cm、正の数）","depth_cm":"湯の深さ（cm、正の数）"},
#  "戻り値":{"liters":"お湯の量（リットル、整数）"},
#  "エラー":"いずれかの寸法が 0 以下、数値でない、または有限でない時は ValueError"}
def bath_water_liters(length_cm, width_cm, depth_cm):
    length = _exact_positive(length_cm, "縦")
    width = _exact_positive(width_cm, "横")
    depth = _exact_positive(depth_cm, "湯の深さ")

    # 立方センチメートルをリットルに直す（1 リットル = 1000 立方センチメートル）
    liters = length * width * depth / 1000

    # 小数第一位以下を切り捨てず、0.5 以上なら切り上げる四捨五入にする
    return math.floor(liters + Fraction(1, 2))
