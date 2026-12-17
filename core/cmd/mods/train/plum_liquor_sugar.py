# 梅酒の氷砂糖の量（U5303）。梅の重さ（グラム）と瓶の容量（リットル）から、氷砂糖の量（グラム、整数）を求める。
# 外部への通信・保存は行わない。
# 判断: 梅の重さは 0 以上の有限の数、瓶の容量は 0 より大きい有限の数とし、どちらも上限は設けない。
import math
from fractions import Fraction

# 梅の重さに掛ける氷砂糖の割合（0.5）
_SUGAR_RATE = Fraction(1, 2)
# 瓶に入れてよい梅の割合（容量の 0.6）
_FILL_RATE = Fraction(6, 10)
# 1 リットルのグラム換算（水と同じ密度として 1000 グラムとする）
_GRAMS_PER_LITER = 1000


# {"責務":{"_exact_number":"値が数値で有限かつ下限以上かを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","下限より小さい値を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"許す最小の値（この値を含む）","strict":"true なら下限を含まない（0 より大きい必要がある時）"},
#  "戻り値":{"Fraction":"確かめた値を正確な有理数にしたもの"},
#  "エラー":"数値でない、有限でない、または下限を外れる時は ValueError"}
def _exact_number(value, name, minimum, strict):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    if value < minimum or (strict and value == minimum):
        raise ValueError(name + "の値が範囲外です")
    return Fraction(repr(value))


# {"責務":{"plum_liquor_sugar":"梅の重さと瓶の容量から氷砂糖の量（グラム、整数）を求める"},
#  "処理":["梅の重さが 0 以上か、瓶の容量が 0 より大きいかを確かめる","瓶に入る梅の量（容量 × 1000 × 0.6）を求め、梅の重さがそれを超えていないかを確かめる","梅の重さに 0.5 を掛ける","小数を四捨五入して整数のグラムにする"],
#  "引数":{"plum_g":"梅の重さ（グラム、0 以上）","bottle_l":"瓶の容量（リットル、0 より大きい）"},
#  "戻り値":{"grams":"氷砂糖の量（グラム、整数）"},
#  "エラー":"数値でない、有限でない、範囲外の時、または梅が瓶に入らない時は ValueError"}
def plum_liquor_sugar(plum_g, bottle_l):
    plum = _exact_number(plum_g, "梅の重さ", 0, False)
    bottle = _exact_number(bottle_l, "瓶の容量", 0, True)

    # 瓶に入れてよい梅の重さ（グラム）を超えたら拒否する
    capacity = bottle * _GRAMS_PER_LITER * _FILL_RATE
    if plum > capacity:
        raise ValueError("梅が瓶に入りきりません")

    # 氷砂糖の量 = 梅 × 0.5。0.5 グラム以上は切り上げる
    return math.floor(plum * _SUGAR_RATE + Fraction(1, 2))
