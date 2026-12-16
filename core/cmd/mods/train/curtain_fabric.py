# カーテンの布の幅（U4617）。窓の幅（cm）とひだの倍率から、必要な布の幅（cm）を求める。
# 外部への通信・保存は行わない。
# {"責務":{"module":"窓の幅とひだの倍率から、カーテンに必要な布の幅（cm）を求める"},
#  "処理":["_exact_number: 数値・有限かを確かめ、正確な有理数に直す","curtain_fabric_width_cm: 倍率の範囲を確かめ、窓の幅に倍率を掛ける"],
#  "補足":"倍率は 1.5 以上 3 以下に限る。この範囲の外は推測で補わず拒否する。"}
import math
from fractions import Fraction

# ひだの倍率の下限と上限（この範囲だけを受け付ける）
PLEAT_RATIO_MIN = Fraction(3, 2)
PLEAT_RATIO_MAX = Fraction(3)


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


# {"責務":{"curtain_fabric_width_cm":"窓の幅に倍率を掛けて、必要な布の幅（cm）を返す"},
#  "処理":["窓の幅を 0 より大きい有限の数として確かめる","倍率が 1.5 以上 3 以下か確かめる","窓の幅に倍率を正確に掛ける"],
#  "引数":{"window_width_cm":"窓の幅（cm、0 より大きい数）","pleat_ratio":"ひだの倍率（1.5 以上 3 以下）"},
#  "戻り値":{"width_cm":"必要な布の幅（cm、数値）"},
#  "エラー":"窓の幅が 0 以下、数値でない、倍率が範囲外、または有限でない時は ValueError"}
def curtain_fabric_width_cm(window_width_cm, pleat_ratio):
    width = _exact_number(window_width_cm, "窓の幅")
    if width <= 0:
        raise ValueError("窓の幅は 0 より大きくしてください")

    ratio = _exact_number(pleat_ratio, "ひだの倍率")
    if ratio < PLEAT_RATIO_MIN or ratio > PLEAT_RATIO_MAX:
        raise ValueError("ひだの倍率は 1.5 以上 3 以下にしてください")

    # 誤差を避けるため有理数のまま掛け、最後に数値へ直す
    return float(width * ratio)
