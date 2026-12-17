# 味噌の塩の量（U5302）。大豆の重さと麹の重さ（グラム）から、塩の量（グラム、整数）を求める。
# 外部への通信・保存は行わない。
# 判断: 大豆と麹の重さは、それぞれ 0 以上 10000 グラム以下の有限の数とする（両端を含む）。
import math
from fractions import Fraction

# 大豆の重さに掛ける塩の割合（0.12）
_SOY_RATE = Fraction(12, 100)
# 麹の重さに掛ける塩の割合（0.06）
_KOJI_RATE = Fraction(6, 100)
# 受け付ける重さの上限（グラム、両端を含む）
_MAX_GRAMS = 10000


# {"責務":{"_exact_weight":"重さが数値で、0 以上 10000 グラム以下の有限の数かを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","範囲外を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる重さ（グラム）","name":"エラー文に出す項目名"},
#  "戻り値":{"Fraction":"確かめた重さを正確な有理数にしたもの"},
#  "エラー":"数値でない、有限でない、または 0〜10000 グラムの外の時は ValueError"}
def _exact_weight(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value < 0 or value > _MAX_GRAMS:
        raise ValueError(name + "は 0 以上 10000 グラム以下の有限の数にしてください")
    return Fraction(repr(value))


# {"責務":{"miso_salt_amount":"大豆と麹の重さから塩の量（グラム、整数）を求める"},
#  "処理":["大豆と麹の重さを範囲内か確かめる","大豆に 0.12、麹に 0.06 を掛けて足す","小数を四捨五入して整数のグラムにする"],
#  "引数":{"soybean_g":"大豆の重さ（グラム、0〜10000）","koji_g":"麹の重さ（グラム、0〜10000）"},
#  "戻り値":{"grams":"塩の量（グラム、整数）"},
#  "エラー":"大豆または麹の重さが数値でない、有限でない、または範囲外の時は ValueError"}
def miso_salt_amount(soybean_g, koji_g):
    soybean = _exact_weight(soybean_g, "大豆の重さ")
    koji = _exact_weight(koji_g, "麹の重さ")

    # 塩の量 = 大豆 × 0.12 + 麹 × 0.06（正確な有理数で計算する）
    salt = soybean * _SOY_RATE + koji * _KOJI_RATE

    # 0.5 グラム以上は切り上げて、整数のグラムにする
    return math.floor(salt + Fraction(1, 2))
