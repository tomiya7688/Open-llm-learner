# 反物から取れる着物の数（U4618）。反物の長さと一着に必要な長さ（cm）から、取れる着物の数（切り捨て）を求める。
# 外部への通信・保存は行わない。
# {"責務":{"module":"反物の長さを一着の長さで割り、取れる着物の数を切り捨てで求める"},
#  "処理":["_exact_number: 数値・有限かを確かめ、正確な有理数に直す","kimono_count: 反物の長さが 0 以上、一着が 0 より大きいことを確かめ、割って切り捨てる"],
#  "補足":"反物の長さが 0 の時は着物の数も 0 になる。割り切れない端の長さは数えない。"}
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


# {"責務":{"kimono_count":"反物の長さを一着の長さで割り、取れる着物の数を切り捨てで返す"},
#  "処理":["反物の長さが 0 以上の有限数か確かめる","一着の長さが 0 より大きい有限数か確かめる","正確な有理数のまま割り、床関数で切り捨てる"],
#  "引数":{"tanmono_length_cm":"反物の長さ（cm、0 以上）","per_kimono_cm":"一着に必要な長さ（cm、0 より大きい数）"},
#  "戻り値":{"count":"取れる着物の数（整数）"},
#  "エラー":"反物の長さが負、一着の長さが 0 以下、数値でない、または有限でない時は ValueError"}
def kimono_count(tanmono_length_cm, per_kimono_cm):
    tanmono = _exact_number(tanmono_length_cm, "反物の長さ")
    if tanmono < 0:
        raise ValueError("反物の長さは 0 以上にしてください")

    per_kimono = _exact_number(per_kimono_cm, "一着に必要な長さ")
    if per_kimono <= 0:
        raise ValueError("一着に必要な長さは 0 より大きくしてください")

    # 割り切れない端の長さは一着に満たないので数えず、切り捨てる
    return math.floor(tanmono / per_kimono)
