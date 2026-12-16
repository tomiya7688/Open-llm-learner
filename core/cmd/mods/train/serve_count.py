#!/usr/bin/env python3
# 来客の人数に合わせた分量を出す純粋な関数。外部への通信はしない。
# {"責務":{"serve_count":"人数・一人分の量・予備の割合から必要な分量を求める"},
#  "処理":["入力の型と範囲を検査する","人数と一人分の量から基本の分量を求める","基本の分量に予備の割合を掛けて切り上げ、足す"],
#  "引数":{"people":"人数（一以上の整数）","per_person":"一人分の量（一以上の整数）","reserve_pct":"予備の割合（%、〇以上の整数）"},
#  "戻り値":{"servings_needed":"{\"基本\": 基本の量, \"予備\": 予備の量, \"合計\": 合計の量} の辞書"},"副作用":{},
#  "エラー":{"ValueError":"人数・量・割合が範囲外、または型が違う"},
#  "補足":["量は整数の単位（グラムや個数など）で扱う","予備は基本の量に割合を掛けた値を切り上げる"]}
import math


def _is_int(value):
    # {"責務":{"_is_int":"真偽値を除いた整数かどうかを判定する"},"処理":["真偽値を除外する","整数かを判定する"],"引数":{"value":"調べる値"},"戻り値":{"ok":"整数なら真"},"副作用":{},"エラー":{}}
    return isinstance(value, int) and not isinstance(value, bool)


def servings_needed(people, per_person, reserve_pct):
    # {"責務":{"servings_needed":"人数に合わせた分量と予備を求める"},
    #  "処理":["人数・一人分の量・予備の割合を検査する","基本の量を人数と一人分の掛け算で求める","予備の量を基本の量の割合分として切り上げる","基本と予備を足して合計を返す"],
    #  "引数":{"people":"人数","per_person":"一人分の量","reserve_pct":"予備の割合（%）"},
    #  "戻り値":{"servings_needed":"基本・予備・合計の辞書"},"副作用":{},"エラー":{"ValueError":"入力が不正"}}
    if not _is_int(people) or people < 1:
        raise ValueError("people は一以上の整数で指定してください")
    if not _is_int(per_person) or per_person < 1:
        raise ValueError("per_person は一以上の整数で指定してください")
    if not _is_int(reserve_pct) or reserve_pct < 0:
        raise ValueError("reserve_pct は〇以上の整数で指定してください")
    base = people * per_person
    # 予備は割合分を切り上げ、基本の量に足す
    reserve = math.ceil(base * reserve_pct / 100)
    return {"基本": base, "予備": reserve, "合計": base + reserve}
