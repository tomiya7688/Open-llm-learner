# 判断: 回数は切り上げで求める（最後の一杯分も入れ直す回数に数える）。水筒の容量の上限は設けない。
# 外部への通信・ファイルI/Oは行わない。
import math
from fractions import Fraction

# 表示に付ける単位
UNIT = "回"


# {"責務":{"_exact_number":"値が int または float で有限であることを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"Fraction":"確かめた値を正確な有理数にしたもの"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _exact_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数で指定してください")
    return Fraction(repr(value))


# {"責務":{"bottle_refills":"一日に飲む量と水筒の容量から、一日に入れ直す回数を切り上げで求める"},
#  "処理":["水筒の容量を 0.1 リットル以上として確かめる","一日に飲む量を 0 より大きく 20 リットル以下として確かめる","一日に飲む量 ÷ 水筒の容量を正確に求める","切り上げる"],
#  "引数":{"drink_liters":"一日に飲む量（リットル、0 より大きく 20 以下）","bottle_liters":"水筒の容量（リットル、0.1 以上）"},
#  "戻り値":{"refills":"一日に入れ直す回数（整数、回）"},
#  "エラー":"容量・飲む量が範囲外、または数値でない時は ValueError"}
def bottle_refills(drink_liters, bottle_liters):
    # 水筒の容量は 0.1 リットル以上
    bottle = _exact_number(bottle_liters, "水筒の容量")
    if bottle < Fraction(1, 10):
        raise ValueError("水筒の容量は 0.1 リットル以上にしてください")

    # 一日に飲む量は 0 より大きく 20 リットル以下
    drink = _exact_number(drink_liters, "一日に飲む量")
    if drink <= 0 or drink > 20:
        raise ValueError("一日に飲む量は 0 より大きく 20 リットル以下にしてください")

    # 割り算の結果を切り上げて、入れ直す回数にする
    return math.ceil(drink / bottle)


# {"責務":{"format_refills":"入れ直す回数を表示用の文字列（例: 3回）にする"},
#  "処理":["回数を整数として確かめる","単位を付けて文字列にする"],
#  "引数":{"refills":"表示する回数（整数）"},
#  "戻り値":{"text":"表示用の文字列"},
#  "エラー":"整数でない時は ValueError"}
def format_refills(refills):
    # 整数でない値は表示しない
    if isinstance(refills, bool) or not isinstance(refills, int):
        raise ValueError("回数は整数で指定してください")
    return str(refills) + UNIT
