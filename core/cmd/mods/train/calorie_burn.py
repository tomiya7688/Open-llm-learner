# 消費カロリーの目安（U4620）。運動の種類・時間（分）・体重（kg）から、消費カロリー（kcal）の目安を求める。
# 外部への通信・保存は行わない。係数の表は呼び出し側が渡す。
# {"責務":{"module":"運動の係数に体重と時間を掛け、消費カロリー（kcal）の目安を求める"},
#  "処理":["_exact_number: 数値・有限かを確かめ、正確な有理数に直す","calorie_burn_kcal: 係数の表と種類、時間、体重を確かめ、係数×体重×時間を求める"],
#  "補足":"係数は「体重 1 kg・1 分あたりの消費カロリー（kcal）」の単位で、呼び出し側が渡す。表に無い種類は推測せず拒否する。"}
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


# {"責務":{"calorie_burn_kcal":"運動の係数に体重と時間を掛け、消費カロリー（kcal）の目安を返す"},
#  "処理":["係数の表が辞書か確かめる","種類が表にあるか確かめる","係数が正の有限数か、体重が正、時間が 0 以上か確かめる","係数×体重×時間を正確に掛けて数値にする"],
#  "引数":{"exercise":"運動の種類（係数の表のキー）","minutes":"運動した時間（分、0 以上）","weight_kg":"体重（kg、0 より大きい数）","coefficients":"種類から係数（kcal/(kg・分)）への辞書"},
#  "戻り値":{"kcal":"消費カロリーの目安（kcal、数値）"},
#  "エラー":"表が辞書でない、種類が表に無い、係数・体重・時間が条件外、または数値でない時は ValueError"}
def calorie_burn_kcal(exercise, minutes, weight_kg, coefficients):
    if not isinstance(coefficients, dict):
        raise ValueError("係数の表は辞書で指定してください")
    if not isinstance(exercise, str) or exercise not in coefficients:
        raise ValueError("運動の種類が係数の表にありません")

    coefficient = _exact_number(coefficients[exercise], "係数")
    if coefficient <= 0:
        raise ValueError("係数は 0 より大きくしてください")

    weight = _exact_number(weight_kg, "体重")
    if weight <= 0:
        raise ValueError("体重は 0 より大きくしてください")

    duration = _exact_number(minutes, "時間")
    if duration < 0:
        raise ValueError("時間は 0 以上にしてください")

    # 誤差を避けるため有理数のまま掛け、最後に数値へ直す
    return float(coefficient * weight * duration)
