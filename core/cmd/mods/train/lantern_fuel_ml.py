# ランタンの燃料の量（U5309）。点灯する時間と一時間あたりの消費量から、必要な燃料の量（ミリリットル）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"点灯時間と消費量から、必要な燃料の量と表示を求める"},
#  "処理":["_check_number: 数値で有限かを確かめ、Decimal にする","lantern_fuel_ml: 時間と消費量を確かめ、時間 × 消費量 × 1.1 を整数ミリリットルに切り上げる"],
#  "補足":"判断: 消費量は 1 以上の数とし、上限は設けない。表示は「N ミリリットル」の文字列にする。計算は Decimal で行い、浮動小数点の誤差で切り上げが変わらないようにする。予備の 10 パーセントは設計書の式どおり 1.1 倍。"}

import math
from decimal import Decimal, ROUND_CEILING


# 結果の単位（設計書の「ミリリットル」）
UNIT = "ミリリットル"

# 点灯する時間の上限（時間）。設計書の値。下限は 0 より大きい数。
HOURS_MAX = 72

# 一時間あたりの消費量の下限（ミリリットル）。判断の値。
ML_PER_HOUR_MIN = 1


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


# {"責務":{"lantern_fuel_ml":"点灯する時間と一時間あたりの消費量から、必要な燃料の量（ミリリットル）を求めて返す"},
#  "処理":["時間が 0 より大きく 72 以下か確かめる","消費量が 1 以上か確かめる","時間 × 消費量 × 1.1 を整数ミリリットルに切り上げる"],
#  "引数":{"hours":"点灯する時間（時間、0 より大きく 72 以下）","ml_per_hour":"一時間あたりの消費量（ミリリットル、1 以上）"},
#  "戻り値":{"ml":"必要な燃料の量（整数、ミリリットル）","unit":"単位（ミリリットル）","text":"表示の文字列（例: 55 ミリリットル）"},
#  "エラー":"時間が範囲外、消費量が 1 未満、または数値でない時は ValueError"}
def lantern_fuel_ml(hours, ml_per_hour):
    # 数値として確かめ、Decimal にする
    hours_value = _check_number(hours, "点灯する時間")
    rate = _check_number(ml_per_hour, "一時間あたりの消費量")

    # 時間は 0 より大きく 72 以下とする
    if hours_value <= 0 or hours_value > HOURS_MAX:
        raise ValueError("点灯する時間は 0 より大きく 72 時間以下にしてください")

    # 消費量は下限以上とする
    if rate < ML_PER_HOUR_MIN:
        raise ValueError("一時間あたりの消費量は 1 ミリリットル以上にしてください")

    # 予備の 10 パーセントを含めて、整数ミリリットルに切り上げる
    ml = _ceil(hours_value * rate * Decimal("1.1"))

    return {"ml": ml, "unit": UNIT, "text": str(ml) + " " + UNIT}
