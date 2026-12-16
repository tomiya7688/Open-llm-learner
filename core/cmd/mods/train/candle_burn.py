# ろうそくの燃焼時間（U4619）。ろうそくの長さと一時間に減る長さ（cm）から、燃焼時間（時間、小数第一位）を求める。
# 外部への通信・保存は行わない。
# {"責務":{"module":"ろうそくの長さを一時間の減りで割り、燃焼時間を小数第一位で求める"},
#  "処理":["_exact_number: 数値・有限かを確かめ、正確な有理数に直す","candle_burn_hours: 長さが 0 以上、減りが 0 より大きいことを確かめ、割って小数第一位に四捨五入する"],
#  "補足":"丸めは四捨五入（0.05 は切り上げ）。浮動小数の誤差を避けるため、有理数のまま計算する。"}
import math
from fractions import Fraction


# {"責務":{"_exact_number":"値が数値で有限であることを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"Fraction":"確かめた値を正確な有理数にしたもの"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _exact_number(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    return Fraction(repr(value))


# {"責務":{"candle_burn_hours":"ろうそくの長さを一時間の減りで割り、燃焼時間（時間）を小数第一位で返す"},
#  "処理":["長さが 0 以上の有限数か確かめる","一時間の減りが 0 より大きい有限数か確かめる","正確に割って 10 倍し、0.5 以上を切り上げて整数にする","10 で割り戻して小数第一位の数にする"],
#  "引数":{"length_cm":"ろうそくの長さ（cm、0 以上）","burn_cm_per_hour":"一時間に減る長さ（cm、0 より大きい数）"},
#  "戻り値":{"hours":"燃焼時間（時間、小数第一位の数値）"},
#  "エラー":"長さが負、減りが 0 以下、数値でない、または有限でない時は ValueError"}
def candle_burn_hours(length_cm, burn_cm_per_hour):
    length = _exact_number(length_cm, "ろうそくの長さ")
    if length < 0:
        raise ValueError("ろうそくの長さは 0 以上にしてください")

    burn = _exact_number(burn_cm_per_hour, "一時間に減る長さ")
    if burn <= 0:
        raise ValueError("一時間に減る長さは 0 より大きくしてください")

    # 十分の一時間の単位に直し、0.5 以上なら切り上げる四捨五入にする
    tenths = math.floor(length / burn * 10 + Fraction(1, 2))
    return float(Fraction(tenths, 10))
