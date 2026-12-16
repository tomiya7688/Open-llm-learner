#!/usr/bin/env python3
# 鉢の用土の量を円柱の体積から求める純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"soil_volume":"鉢の寸法と本数から、必要な用土の量をリットルで求める"},
#  "処理":["入力の型と正の値を検査する","円柱の体積を cm3 で求める","本数を掛けてリットルに換算し、小数第一位に丸める"],
#  "引数":[],"戻り値":[],"副作用":{}}
import math


# {"責務":{"_check_positive_number":"引数が 0 より大きい数であることを検査する"},"処理":["bool を除外して int か float か確かめる","0 以下・非有限の値を拒否する"],"引数":{"name":"エラー表示に使う引数名","value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"エラー":{"ValueError":"数でない、0 以下、または有限でない時"},"補足":["bool は int の一種だが、寸法として扱わないため拒否する"]}
def _check_positive_number(name, value):
    # bool は int の部分型なので、真偽値を寸法として受け付けないよう先に除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # 無限大や NaN は体積にできないので拒否する
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} は 0 より大きい有限の数で指定してください")


# {"責務":{"soil_liters":"鉢の直径・深さ・本数から、必要な用土の量をリットルで求める"},"処理":["直径・深さを検査する","本数を検査する（1 以上の整数）","半径と深さから一鉢の体積（cm3）を求める","本数を掛けて 1000 で割り、リットルにする","小数第一位に丸める"],"引数":{"diameter_cm":"鉢の直径（cm、正の数）","depth_cm":"鉢の深さ（cm、正の数）","count":"鉢の本数（1 以上の整数）"},"戻り値":{"liters":"必要な用土の量（リットル、小数第一位）"},"副作用":{},"エラー":{"ValueError":"直径・深さが正の数でない、または本数が 1 以上の整数でない時"},"補足":["体積は円柱として π × 半径² × 深さで求める","1 リットルは 1000 cm3 とする"]}
def soil_liters(diameter_cm, depth_cm, count):
    # 寸法が正の数かを先に確かめる
    _check_positive_number("diameter_cm", diameter_cm)
    _check_positive_number("depth_cm", depth_cm)
    # 本数は鉢の数なので、1 以上の整数だけを受け付ける
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("count は整数で指定してください")
    if count < 1:
        raise ValueError("count は 1 以上で指定してください")
    # 直径の半分を半径にして、一鉢の円柱の体積（cm3）を求める
    radius = diameter_cm / 2
    volume_cm3 = math.pi * radius * radius * depth_cm
    # 本数を掛けてから、1000 cm3 を 1 リットルとして換算する
    liters = volume_cm3 * count / 1000
    # 小数第一位に丸めて返す
    return round(liters, 1)
