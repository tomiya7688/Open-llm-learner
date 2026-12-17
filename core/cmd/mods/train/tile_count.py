# 床のタイルの枚数（U5306）。床の幅と奥行き、タイルの一辺（センチメートル）から必要な枚数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"床の寸法とタイルの一辺から、必要な枚数と表示を求める"},
#  "処理":["_check_number: 数値で有限かを確かめ、Decimal にする","tile_count: 寸法と一辺の範囲を確かめ、縦と横の枚数を切り上げ、1.1 倍して切り上げる"],
#  "補足":"判断: 寸法は 0 より大きい数（上限は設けない）とし、表示は「N 枚」の文字列にする。計算は Decimal で行い、浮動小数点の誤差で切り上げが変わらないようにする。割れと切り落としの 10 パーセントは設計書の式どおり 1.1 倍。"}

import math
from decimal import Decimal, ROUND_CEILING


# 結果の単位（設計書の「枚」）
UNIT = "枚"

# タイルの一辺の許容範囲（センチメートル）。設計書の値。
TILE_MIN_CM = 1
TILE_MAX_CM = 120


# {"責務":{"_check_number":"値が bool を除く有限の数であることを確かめ、Decimal にして返す"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する","str(値) から Decimal を作る"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す名前"},
#  "戻り値":{"decimal":"確かめた値の Decimal"},
#  "エラー":"数値でない、bool、有限でない時は ValueError"}
def _check_number(value, name):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan と無限大は計算できないため拒否する
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    return Decimal(str(value))


# {"責務":{"_ceil":"Decimal を切り上げて整数にする"},
#  "処理":["ROUND_CEILING で整数に丸める","int に変換して返す"],
#  "引数":{"value":"切り上げる Decimal"},
#  "戻り値":{"int":"切り上げた整数"}}
def _ceil(value):
    return int(value.to_integral_value(rounding=ROUND_CEILING))


# {"責務":{"tile_count":"床の幅と奥行き、タイルの一辺から必要なタイルの枚数を求めて返す"},
#  "処理":["幅・奥行きが 0 より大きいか確かめる","一辺が 1 以上 120 以下か確かめる","縦を幅 ÷ 一辺、横を奥行き ÷ 一辺として切り上げる","縦 × 横 × 1.1 を切り上げる"],
#  "引数":{"width_cm":"床の幅（センチメートル）","depth_cm":"床の奥行き（センチメートル）","tile_cm":"タイルの一辺（センチメートル、1 以上 120 以下）"},
#  "戻り値":{"count":"必要な枚数（整数、枚）","unit":"単位（枚）","text":"表示の文字列（例: 77 枚）"},
#  "エラー":"寸法が 0 以下、または一辺が 1 から 120 の範囲外、数値でない時は ValueError"}
def tile_count(width_cm, depth_cm, tile_cm):
    # 数値として確かめ、Decimal にする
    width = _check_number(width_cm, "床の幅")
    depth = _check_number(depth_cm, "床の奥行き")
    tile = _check_number(tile_cm, "タイルの一辺")

    # 寸法は 0 より大きいことを確かめる
    if width <= 0 or depth <= 0:
        raise ValueError("床の寸法は 0 より大きくしてください")

    # タイルの一辺が許容範囲にあるか確かめる
    if tile < TILE_MIN_CM or tile > TILE_MAX_CM:
        raise ValueError("タイルの一辺は 1 から 120 センチメートルにしてください")

    # 縦と横の枚数を、それぞれ切り上げて求める
    vertical = _ceil(width / tile)
    horizontal = _ceil(depth / tile)

    # 割れと切り落としの 10 パーセントを足し、切り上げる
    count = _ceil(Decimal(vertical * horizontal) * Decimal("1.1"))

    return {"count": count, "unit": UNIT, "text": str(count) + " " + UNIT}
