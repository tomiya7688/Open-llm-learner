# 壁の面積と開口の面積から、壁紙の必要な本数を出す（U5505）。引数の面積（平方メートル）から必要な本数を返す。
# 外部への通信・保存は行わない。
# 判断: 開口が壁と同じ面積なら本数は 0 とし、計算は分数で行って切り上げの誤差を避ける。戻り値は整数（本）にする。
# {"責務":{"module":"壁の面積と開口の面積から、壁紙の必要な本数を求める"},
#  "処理":["_check_number: 数値・有限・範囲を確かめる","wall_covering_rolls: (壁 − 開口) × 1.1 ÷ 5.3 を分数で求め、切り上げる"],
#  "補足":"1.1 は余裕、5.3 は一本の面積（平方メートル）。浮動小数の誤差で切り上げが狂わないよう、Fraction を使う。"}
import math
from fractions import Fraction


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


# {"責務":{"wall_covering_rolls":"壁の面積と開口の面積から、必要な壁紙の本数を求める"},
#  "処理":["壁の面積を範囲内か確かめる","開口の面積を 0 から壁の面積までの範囲で確かめる","(壁 − 開口) × 1.1 ÷ 5.3 を分数で求める","切り上げて整数にして返す"],
#  "引数":{"wall_m2":"壁の面積（平方メートル、1〜200）","opening_m2":"窓・扉の面積（平方メートル、0 から壁の面積まで）"},
#  "戻り値":{"rolls":"必要な本数（整数）"},
#  "副作用":"なし",
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def wall_covering_rolls(wall_m2, opening_m2):
    _check_number(wall_m2, "壁の面積", 1, 200)
    _check_number(opening_m2, "開口の面積", 0, wall_m2)

    # 文字列から分数を作り、1.1 と 5.3 を正確に掛けて割る
    area = Fraction(str(wall_m2)) - Fraction(str(opening_m2))
    needed = area * Fraction("1.1") / Fraction("5.3")

    # 切り上げて本数にする（分数なので、ちょうど整数の時は増やさない）
    return math.ceil(needed)
