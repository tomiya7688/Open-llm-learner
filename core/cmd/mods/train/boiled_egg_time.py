# ゆで卵の茹で時間（U5301）。卵の重さ（グラム）と好み（半熟・固ゆで）から、茹で時間（分、整数）を求める。
# 外部への通信・保存は行わない。
# 判断: 「60 グラムを超えるごと」は、60 グラムを超えた分を 10 グラム単位で切り捨てて段数を数え、1 段ごとに 0.5 分を足す（60〜69 グラムは 0 段、70〜79 グラムは 1 段）。
import math
from fractions import Fraction

# 好みごとの基準の茹で時間（分）
_BASE_MINUTES = {"半熟": 6, "固ゆで": 10}
# 受け付ける卵の重さの下限と上限（グラム、両端を含む）
_MIN_GRAMS = 30
_MAX_GRAMS = 120


# {"責務":{"_exact_grams":"卵の重さが数値で、30〜120 グラムの有限の数かを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","範囲外を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる卵の重さ（グラム）"},
#  "戻り値":{"Fraction":"確かめた重さを正確な有理数にしたもの"},
#  "エラー":"数値でない、有限でない、または 30〜120 グラムの外の時は ValueError"}
def _exact_grams(value):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("卵の重さは数値で指定してください")
    if not math.isfinite(value) or value < _MIN_GRAMS or value > _MAX_GRAMS:
        raise ValueError("卵の重さは 30〜120 グラムの有限の数にしてください")
    return Fraction(repr(value))


# {"責務":{"boiled_egg_time":"卵の重さと好みから茹で時間（分、整数）を求める"},
#  "処理":["好みが半熟か固ゆでかを確かめる","卵の重さを範囲内か確かめる","60 グラムを超えた分の段数に 0.5 分を掛けて基準に足す","小数を四捨五入して整数の分にする"],
#  "引数":{"weight_g":"卵の重さ（グラム、30〜120）","preference":"好み（「半熟」または「固ゆで」）"},
#  "戻り値":{"minutes":"茹で時間（分、整数）"},
#  "エラー":"好みが未知、または卵の重さが数値でない・範囲外の時は ValueError",
#  "補足":"四捨五入は 0.5 以上を切り上げる。"}
def boiled_egg_time(weight_g, preference):
    if not isinstance(preference, str) or preference not in _BASE_MINUTES:
        raise ValueError("好みは「半熟」か「固ゆで」にしてください")
    weight = _exact_grams(weight_g)
    base = Fraction(_BASE_MINUTES[preference])

    # 60 グラムを超えた分を 10 グラム単位で数え、1 段ごとに 0.5 分を足す
    steps = math.floor((weight - 60) / 10) if weight > 60 else 0
    total = base + Fraction(steps, 2)

    # 0.5 分以上は切り上げて、整数の分にする
    return math.floor(total + Fraction(1, 2))
