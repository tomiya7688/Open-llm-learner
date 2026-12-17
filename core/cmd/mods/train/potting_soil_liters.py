# 鉢の直径と高さから、鉢植えに必要な用土の量（リットル）を出す（U5502）。引数の寸法（センチメートル）から用土の量を返す。
# 外部への通信・保存は行わない。
# 判断: 四捨五入は小数第二位の half-up とし、戻り値は小数第二位までの float（リットル）にする。
# {"責務":{"module":"鉢の直径と高さから、鉢植えに必要な用土の量を求める"},
#  "処理":["_check_number: 数値・有限・範囲を確かめる","potting_soil_liters: 円周率 × (直径 ÷ 2)² × 高さ ÷ 1000 を小数第二位に四捨五入する"],
#  "補足":"円周率は math.pi を使うため、結果は浮動小数の値を文字列にしてから Decimal で丸める。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が数値で有限かつ範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","low 以上 high 以下か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"許す最小値（含む）","high":"許す最大値（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan と無限大は計算できないので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or value > high:
        raise ValueError(name + "は" + str(low) + "以上" + str(high) + "以下にしてください")
    return value


# {"責務":{"potting_soil_liters":"鉢の直径と高さから、鉢植えに必要な用土の量（リットル）を求める"},
#  "処理":["直径と高さを範囲内か確かめる","半径の二乗に円周率と高さを掛けて立方センチメートルを求める","1000 で割ってリットルにする","小数第二位に half-up で四捨五入し、float にして返す"],
#  "引数":{"diameter_cm":"鉢の直径（センチメートル、5〜60）","height_cm":"鉢の高さ（センチメートル、5〜60）"},
#  "戻り値":{"liters":"用土の量（リットル、小数第二位までの float）"},
#  "副作用":"なし",
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def potting_soil_liters(diameter_cm, height_cm):
    _check_number(diameter_cm, "鉢の直径", 5, 60)
    _check_number(height_cm, "鉢の高さ", 5, 60)

    # 円の面積（半径の二乗 × 円周率）に高さを掛け、立方センチメートルからリットルにする
    radius = diameter_cm / 2
    liters = math.pi * radius * radius * height_cm / 1000

    # 文字列から Decimal にして、小数第二位に half-up で四捨五入する
    rounded = Decimal(repr(liters)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(rounded)
