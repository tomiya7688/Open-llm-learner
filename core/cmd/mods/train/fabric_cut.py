#!/usr/bin/env python3
# 布の必要な長さと切り取る枚数を求める純粋な関数。外部への通信はしない。
# {"責務":{"fabric_cut":"布の幅に合わせて部品を並べ、必要な布の長さと幅方向の枚数を求める"},
#  "処理":["寸法と枚数の型と範囲を検査する","布の幅に入る部品の枚数（幅方向）を求める","必要な段数から布の長さを求める"],
#  "引数":{"fabric_width":"布の幅（正の整数）","piece_width":"部品の幅（正の整数）","piece_height":"部品の高さ（正の整数）","count":"部品の枚数（0 以上の整数）"},
#  "戻り値":{"length":"必要な布の長さ","per_row":"布の幅方向に切り取れる枚数"},"副作用":{},"エラー":{"ValueError":"型や範囲が不正、または部品が布の幅に入らない"}}

import math


def _check_int(value, name, minimum):
    # {"責務":{"_check_int":"整数であることと最小値を検査する"},"引数":{"value":"検査する値","name":"エラー表示に使う名前","minimum":"許す最小値"},"戻り値":{},"副作用":{},"エラー":{"ValueError":"整数でない、または最小値より小さい"}}
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " は整数である必要があります")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上である必要があります")


def fabric_needed(fabric_width, piece_width, piece_height, count):
    # {"責務":{"fabric_needed":"部品を布の幅に並べたときの必要な布の長さと幅方向の枚数を返す"},"処理":["各値を検査する","部品が布の幅に入るか確かめる","幅方向の枚数を求める","段数に高さを掛けて長さを求める"],"引数":{"fabric_width":"布の幅","piece_width":"部品の幅","piece_height":"部品の高さ","count":"部品の枚数"},"戻り値":{"length":"必要な布の長さ","per_row":"幅方向に切り取れる枚数"},"副作用":{},"エラー":{"ValueError":"不正な入力、または部品が布に入らない"}}
    # 各値の検査（布と部品は1以上、枚数は0以上）
    _check_int(fabric_width, "布の幅", 1)
    _check_int(piece_width, "部品の幅", 1)
    _check_int(piece_height, "部品の高さ", 1)
    _check_int(count, "部品の枚数", 0)
    # 部品が布の幅に入らない場合は切り取れない
    if piece_width > fabric_width:
        raise ValueError("部品の幅が布の幅を超えています")
    # 幅方向に並べられる枚数（回転はしない）
    per_row = fabric_width // piece_width
    # 必要な段数と布の長さ（枚数が 0 なら段数も 0）
    rows = math.ceil(count / per_row) if count > 0 else 0
    length = rows * piece_height
    return {"length": length, "per_row": per_row}
