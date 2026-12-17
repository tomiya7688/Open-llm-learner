# 芝生の種の量（U5307）。芝を張る面積と芝の種類から、必要な種の量（グラム）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"芝の面積と種類から、必要な種の量と表示を求める"},
#  "処理":["_check_number: 数値で有限かを確かめ、Decimal にする","grass_seed_grams: 面積と種類を確かめ、面積 × 種類ごとの量を切り上げる"],
#  "補足":"判断: 種類は「一般」「日陰」の文字列のみとし、表示は「N グラム」の文字列にする。計算は Decimal で行い、浮動小数点の誤差で切り上げが変わらないようにする。"}

import math
from decimal import Decimal, ROUND_CEILING


# 結果の単位（設計書の「グラム」）
UNIT = "グラム"

# 種類ごとの量（グラム毎平方メートル）。設計書の値。
SEED_GRAMS_PER_M2 = {"一般": 35, "日陰": 40}

# 面積の上限（平方メートル）。設計書の値。下限は 0 より大きい数。
AREA_MAX_M2 = 1000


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


# {"責務":{"grass_seed_grams":"芝を張る面積と種類から、必要な種の量（グラム）を求めて返す"},
#  "処理":["面積が 0 より大きく 1000 以下か確かめる","種類が一般か日陰かを確かめる","面積 × 種類ごとの量を切り上げる"],
#  "引数":{"area_m2":"芝を張る面積（平方メートル、0 より大きく 1000 以下）","kind":"芝の種類（「一般」または「日陰」）"},
#  "戻り値":{"grams":"必要な種の量（整数、グラム）","unit":"単位（グラム）","text":"表示の文字列（例: 438 グラム）"},
#  "エラー":"面積が範囲外、種類が一般・日陰以外、または数値でない時は ValueError"}
def grass_seed_grams(area_m2, kind):
    # 面積を数値として確かめ、Decimal にする
    area = _check_number(area_m2, "面積")

    # 面積は 0 より大きく 1000 以下とする
    if area <= 0 or area > AREA_MAX_M2:
        raise ValueError("面積は 0 より大きく 1000 平方メートル以下にしてください")

    # 種類は表にあるものだけを受け付ける（推測しない）
    if not isinstance(kind, str) or kind not in SEED_GRAMS_PER_M2:
        raise ValueError("芝の種類は「一般」か「日陰」にしてください")

    # 面積 × 種類ごとの量を切り上げる
    grams = _ceil(area * Decimal(SEED_GRAMS_PER_M2[kind]))

    return {"grams": grams, "unit": UNIT, "text": str(grams) + " " + UNIT}
