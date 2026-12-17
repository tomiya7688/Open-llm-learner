# レンガの枚数（U5308）。壁の幅と高さ、レンガ一枚の幅と高さ（センチメートル）から必要な枚数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"壁の寸法とレンガの寸法から、必要な枚数と表示を求める"},
#  "処理":["_check_number: 数値で有限かを確かめ、Decimal にする","_check_dimension: 寸法が 1 以上 5000 以下かを確かめる","brick_count: 縦と横の枚数を切り上げ、縦 × 横 × 1.05 を切り上げる"],
#  "補足":"判断: 表示は「N 枚」の文字列にする。寸法は数で受け取り、範囲は 1 以上 5000 以下とする。計算は Decimal で行い、浮動小数点の誤差で切り上げが変わらないようにする。割れの 5 パーセントは設計書の式どおり 1.05 倍。"}

import math
from decimal import Decimal, ROUND_CEILING


# 結果の単位（設計書の「枚」）
UNIT = "枚"

# 寸法の許容範囲（センチメートル）。設計書の値。
DIMENSION_MIN_CM = 1
DIMENSION_MAX_CM = 5000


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


# {"責務":{"_check_dimension":"寸法が 1 以上 5000 以下の数であることを確かめ、Decimal にして返す"},
#  "処理":["数値として確かめる","範囲の外なら拒否する"],
#  "引数":{"value":"確かめる寸法（センチメートル）","name":"エラー文に出す名前"},
#  "戻り値":{"decimal":"確かめた寸法の Decimal"},
#  "エラー":"数値でない、または 1 から 5000 の範囲外の時は ValueError"}
def _check_dimension(value, name):
    decimal_value = _check_number(value, name)
    # 寸法は 1 以上 5000 以下に限る
    if decimal_value < DIMENSION_MIN_CM or decimal_value > DIMENSION_MAX_CM:
        raise ValueError(name + "は 1 から 5000 センチメートルにしてください")
    return decimal_value


# {"責務":{"_ceil":"Decimal を切り上げて整数にする"},
#  "処理":["ROUND_CEILING で整数に丸める","int に変換して返す"],
#  "引数":{"value":"切り上げる Decimal"},
#  "戻り値":{"int":"切り上げた整数"}}
def _ceil(value):
    return int(value.to_integral_value(rounding=ROUND_CEILING))


# {"責務":{"brick_count":"壁の寸法とレンガの寸法から、必要なレンガの枚数を求めて返す"},
#  "処理":["四つの寸法を 1 以上 5000 以下か確かめる","縦を壁の高さ ÷ レンガの高さ、横を壁の幅 ÷ レンガの幅として切り上げる","縦 × 横 × 1.05 を切り上げる"],
#  "引数":{"wall_width_cm":"壁の幅（センチメートル、1 以上 5000 以下）","wall_height_cm":"壁の高さ（センチメートル、1 以上 5000 以下）","brick_width_cm":"レンガ一枚の幅（センチメートル、1 以上 5000 以下）","brick_height_cm":"レンガ一枚の高さ（センチメートル、1 以上 5000 以下）"},
#  "戻り値":{"count":"必要な枚数（整数、枚）","unit":"単位（枚）","text":"表示の文字列（例: 105 枚）"},
#  "エラー":"寸法が 1 から 5000 の範囲外、または数値でない時は ValueError"}
def brick_count(wall_width_cm, wall_height_cm, brick_width_cm, brick_height_cm):
    # 四つの寸法を確かめ、Decimal にする
    wall_width = _check_dimension(wall_width_cm, "壁の幅")
    wall_height = _check_dimension(wall_height_cm, "壁の高さ")
    brick_width = _check_dimension(brick_width_cm, "レンガの幅")
    brick_height = _check_dimension(brick_height_cm, "レンガの高さ")

    # 縦と横の枚数を、それぞれ切り上げて求める
    vertical = _ceil(wall_height / brick_height)
    horizontal = _ceil(wall_width / brick_width)

    # 割れの 5 パーセントを足し、切り上げる
    count = _ceil(Decimal(vertical * horizontal) * Decimal("1.05"))

    return {"count": count, "unit": UNIT, "text": str(count) + " " + UNIT}
