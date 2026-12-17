# 引っ越しの箱の数（U5513）。荷物の容積と箱の容積から、必要な箱の数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 切り上げの前の割り算と 1.2 の掛け算は Decimal で行い、小数の誤差で数が一つ増えないようにする。

import math
from decimal import Decimal

# 判断: 荷物の容積は 1〜5000 リットル、箱の容積は 1〜200 リットルの範囲に限る（設計書の範囲）。
_VOLUME_MIN = 1
_VOLUME_MAX = 5000
_BOX_MIN = 1
_BOX_MAX = 200
# 余裕の係数（設計書の式の 1.2）
_MARGIN = Decimal("1.2")


# {"責務":{"_check_liters":"容積が有限の数値で、許す範囲に入るかを確かめる"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する","範囲外を拒否する"],
#  "引数":{"value":"確かめる容積（リットル）","name":"エラー文に使う名前","low":"許す下限","high":"許す上限"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_liters(value, name, low, high):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan や無限大は容積として扱わない
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数値で指定してください")
    # 範囲外は拒否する
    if value < low or value > high:
        raise ValueError(name + "は " + str(low) + " から " + str(high) + " リットルの間で指定してください")


# {"責務":{"box_count_for_move":"荷物の容積と箱の容積から、必要な箱の数を切り上げで求める"},
#  "処理":["荷物と箱の容積を確かめる","荷物 ÷ 箱 × 1.2 を Decimal で求める","切り上げて整数の箱の数にする"],
#  "引数":{"volume":"荷物の容積（リットル、1〜5000）","box":"箱の容積（リットル、1〜200）"},
#  "戻り値":{"count":"必要な箱の数（1 以上の整数）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError",
#  "補足":["数 = 切り上げ(荷物 ÷ 箱 × 1.2)。余裕の 1.2 倍を見込む"]}
def box_count_for_move(volume, box):
    # 荷物と箱の容積を確かめる
    _check_liters(volume, "荷物の容積", _VOLUME_MIN, _VOLUME_MAX)
    _check_liters(box, "箱の容積", _BOX_MIN, _BOX_MAX)
    # 数値を文字列経由で Decimal にし、二進の誤差を避ける
    needed = Decimal(repr(volume)) / Decimal(repr(box)) * _MARGIN
    # 切り上げて箱の数にする
    return math.ceil(needed)
