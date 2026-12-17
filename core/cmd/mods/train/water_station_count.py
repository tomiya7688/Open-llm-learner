# 給水所の数（U5515）。距離と給水の間隔から、給水所の数を切り捨てで求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 距離と間隔の割り算は Decimal で行い、小数の誤差で切り捨ての結果が一つずれないようにする。距離が間隔より短い時は 0 を返す。

import math
from decimal import Decimal

# 判断: 距離は 1〜100 キロメートル、間隔は 0.5〜20 キロメートルの範囲に限る（設計書の範囲）。
_DISTANCE_MIN = 1
_DISTANCE_MAX = 100
_INTERVAL_MIN = 0.5
_INTERVAL_MAX = 20


# {"責務":{"_check_km":"キロメートルの値が有限で、許す範囲に入るかを確かめる"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する","範囲外を拒否する"],
#  "引数":{"value":"確かめる値（キロメートル）","name":"エラー文に使う名前","low":"許す下限","high":"許す上限"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_km(value, name, low, high):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan や無限大は扱わない
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数値で指定してください")
    # 範囲外は拒否する
    if value < low or value > high:
        raise ValueError(name + "は " + str(low) + " から " + str(high) + " キロメートルの間で指定してください")


# {"責務":{"water_station_count":"距離と給水の間隔から、給水所の数を切り捨てで求める"},
#  "処理":["距離と間隔の範囲を確かめる","距離 ÷ 間隔を Decimal で求める","切り捨てて整数の数にする"],
#  "引数":{"distance_km":"距離（キロメートル、1〜100）","interval_km":"給水の間隔（キロメートル、0.5〜20）"},
#  "戻り値":{"count":"給水所の数（0 以上の整数）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError",
#  "補足":["数 = 切り捨て(距離 ÷ 間隔)。距離が間隔より短い時は 0 になる"]}
def water_station_count(distance_km, interval_km):
    # 距離と間隔の範囲を確かめる
    _check_km(distance_km, "距離", _DISTANCE_MIN, _DISTANCE_MAX)
    _check_km(interval_km, "給水の間隔", _INTERVAL_MIN, _INTERVAL_MAX)
    # 文字列経由で Decimal にし、割り算の結果を切り捨てる
    return math.floor(Decimal(repr(distance_km)) / Decimal(repr(interval_km)))
