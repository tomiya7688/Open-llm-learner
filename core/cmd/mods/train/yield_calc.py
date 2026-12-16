#!/usr/bin/env python3
# 歩留まりから必要な材料の量を求める純粋な関数。外部への通信はしない。
# {"責務":{"yield_calc":"目標の量と歩留まりから、必要な材料の量を切り上げて求める"},
#  "処理":["入力の型と範囲を検査する","小数は文字列経由で有理数にして誤差を避ける","目標の量を歩留まりで割り、切り上げる"],
#  "引数":{"target":"目標の量（0 以上）","yield_rate":"歩留まり（0 より大きく 1 以下）"},
#  "戻り値":{"required":"必要な材料の量（整数に切り上げた値）"},"副作用":{},"エラー":{"ValueError":"型や範囲が不正"}}

import math
from fractions import Fraction


def _to_fraction(value, name):
    # {"責務":{"_to_fraction":"数値を誤差の無い有理数に変える"},"引数":{"value":"int または float","name":"エラー表示に使う名前"},"戻り値":{"fraction":"有理数"},"副作用":{},"エラー":{"ValueError":"数値でないか有限でない"}}
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " は数値である必要があります")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(name + " は有限の数である必要があります")
    # float は表示文字列を経由して十進の値として扱う（0.7 を 0.7 のまま扱うため）
    if isinstance(value, float):
        return Fraction(repr(value))
    return Fraction(value)


def required_input(target, yield_rate):
    # {"責務":{"required_input":"目標の量と歩留まりから、必要な材料の量を切り上げて返す"},"処理":["目標の量が 0 以上か検査する","歩留まりが 0 より大きく 1 以下か検査する","目標の量を歩留まりで割って切り上げる"],"引数":{"target":"目標の量","yield_rate":"歩留まり"},"戻り値":{"required":"必要な材料の量"},"副作用":{},"エラー":{"ValueError":"目標の量が負、または歩留まりが範囲外"}}
    # 目標の量を有理数にする
    goal = _to_fraction(target, "目標の量")
    if goal < 0:
        raise ValueError("目標の量は 0 以上である必要があります")
    # 歩留まりを有理数にして範囲を確かめる
    rate = _to_fraction(yield_rate, "歩留まり")
    if rate <= 0 or rate > 1:
        raise ValueError("歩留まりは 0 より大きく 1 以下である必要があります")
    # 必要な量を求めて切り上げる
    return math.ceil(goal / rate)
