#!/usr/bin/env python3
# ケーキを人数に合わせて切り分ける角度を求める純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"cake_slices":"人数から、一切れごとの角度（度）の一覧を求める"},
#  "処理":["人数を検査する","360 を人数で割った整数の角度を基本とする","余りの度数を先頭の切れに一度ずつ加える"],
#  "引数":[],"戻り値":[],"副作用":{}}
import math


# {"責務":{"_check_people":"人数が切り分けられる正の整数であることを検査する"},"処理":["bool を除外して int か確かめる","1 以上 360 以下か確かめる"],"引数":{"people":"人数"},"戻り値":{"なし":"検査に通れば何も返さない"},"エラー":{"ValueError":"整数でない、1 未満、または 360 を超える時"},"補足":["360 を超えると 0 度の切れが出るため拒否する"]}
def _check_people(people):
    # bool は int の部分型なので、真偽値を人数として受け付けないよう先に除く
    if isinstance(people, bool) or not isinstance(people, int):
        raise ValueError("people は整数で指定してください")
    if people < 1:
        raise ValueError("people は 1 以上で指定してください")
    # 0 度の切れを作らないよう、360 以下に限る
    if people > 360:
        raise ValueError("people は 360 以下で指定してください")


# {"責務":{"slice_angles":"人数に合わせて、一切れごとの角度（度）を整数で求める"},"処理":["人数を検査する","360 を人数で割った商を各切れの基本の角度にする","余りの度数を先頭の切れから一度ずつ加える"],"引数":{"people":"人数（1 以上 360 以下の整数）"},"戻り値":{"angles":"一切れごとの角度（度、整数）の一覧。合計は 360"},"副作用":{},"エラー":{"ValueError":"people が整数でない、1 未満、または 360 を超える時"},"補足":["余りは先頭の切れに一度ずつ配り、切れの角度が一度だけ大きくなる","人数が 1 の時は 360 の一切れになる"]}
def slice_angles(people):
    # 人数が正しい整数かを先に確かめる
    _check_people(people)
    # 一切れの基本の角度と、配りきれない余りの度数を求める
    base, remainder = divmod(360, people)
    # 先頭の切れから、余りの度数を一度ずつ加える
    angles = []
    for index in range(people):
        if index < remainder:
            angles.append(base + 1)
        else:
            angles.append(base)
    return angles
