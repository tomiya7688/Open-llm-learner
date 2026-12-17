# 布の必要な長さ（U5514）。作品の長さ、縫い代、枚数から布の長さ（メートル）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 結果は 0.1 メートル単位で切り上げる。計算は Decimal で行い、小数の誤差で切り上げが一段ずれないようにする。

import math
from decimal import Decimal, ROUND_CEILING

# 判断: 作品の長さは 1〜300 センチメートル、縫い代は 0〜5 センチメートル、枚数は 1〜50 とする（設計書の範囲）。
_LENGTH_MIN = 1
_LENGTH_MAX = 300
_SEAM_MIN = 0
_SEAM_MAX = 5
_PIECES_MIN = 1
_PIECES_MAX = 50


# {"責務":{"_check_number":"数値が有限で、許す範囲に入るかを確かめる"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する","範囲外を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に使う名前","low":"許す下限","high":"許す上限"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan や無限大は扱わない
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数値で指定してください")
    # 範囲外は拒否する
    if value < low or value > high:
        raise ValueError(name + "は " + str(low) + " から " + str(high) + " の間で指定してください")


# {"責務":{"fabric_length_m":"作品の長さ、縫い代、枚数から布の必要な長さ（メートル）を求める"},
#  "処理":["各入力の範囲を確かめる","(作品 + 縫い代 × 2) × 枚数 ÷ 100 を Decimal で求める","0.1 メートル単位で切り上げる"],
#  "引数":{"length_cm":"作品の長さ（センチメートル、1〜300）","seam_cm":"縫い代（センチメートル、0〜5）","pieces":"枚数（1〜50、整数）"},
#  "戻り値":{"meters":"布の必要な長さ（メートル、小数第一位までの実数）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError",
#  "補足":["長さ = 切り上げ0.1((作品 + 縫い代 × 2) × 枚数 ÷ 100)。縫い代は両側に付く"]}
def fabric_length_m(length_cm, seam_cm, pieces):
    # 各入力の範囲を確かめる
    _check_number(length_cm, "作品の長さ", _LENGTH_MIN, _LENGTH_MAX)
    _check_number(seam_cm, "縫い代", _SEAM_MIN, _SEAM_MAX)
    _check_number(pieces, "枚数", _PIECES_MIN, _PIECES_MAX)
    # 枚数は整数だけを受け付ける
    if not isinstance(pieces, int) or isinstance(pieces, bool):
        raise ValueError("枚数は整数で指定してください")
    # 文字列経由で Decimal にし、センチメートルからメートルへ換算する
    cm = (Decimal(repr(length_cm)) + Decimal(repr(seam_cm)) * 2) * pieces
    meters = cm / Decimal(100)
    # 0.1 メートル単位で切り上げる
    return float(meters.quantize(Decimal("0.1"), rounding=ROUND_CEILING))
