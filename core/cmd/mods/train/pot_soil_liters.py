# 鉢の土の量（U5305）。鉢の直径と深さ（センチメートル）から、土の量（リットル、小数第一位）を求める。
# 外部への通信・保存は行わない。
# 判断: 円周率は小数点以下 20 桁の値を使い、計算は Decimal で行う（小数第一位の切り上げを正確にするため）。
import math
from decimal import Decimal, ROUND_CEILING

# 円周率（小数点以下 20 桁）
_PI = Decimal("3.14159265358979323846")
# 土の量に掛ける割合（割れや締固めを見込んだ 0.9）
_SOIL_RATE = Decimal("0.9")
# 直径の下限と上限（センチメートル、両端を含む）
_MIN_DIAMETER = 5
_MAX_DIAMETER = 100
# 深さの下限と上限（センチメートル、両端を含む）
_MIN_DEPTH = 3
_MAX_DEPTH = 100


# {"責務":{"_exact_length":"長さが数値で、下限と上限の間の有限の数かを確かめ、Decimal で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","範囲外を拒否する","repr の文字列から Decimal に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる長さ（センチメートル）","name":"エラー文に出す項目名","minimum":"許す最小の値","maximum":"許す最大の値"},
#  "戻り値":{"Decimal":"確かめた長さを正確な十進数にしたもの"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _exact_length(value, name, minimum, maximum):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value < minimum or value > maximum:
        raise ValueError(name + "の値が範囲外です")
    return Decimal(repr(value))


# {"責務":{"pot_soil_liters":"鉢の直径と深さから土の量（リットル、小数第一位）を求める"},
#  "処理":["直径と深さを範囲内か確かめる","半径 = 直径 ÷ 2 を求める","半径 × 半径 × 円周率 × 深さで体積（立方センチメートル）を求める","1000 で割って 0.9 を掛け、リットルにする","小数第一位を切り上げる"],
#  "引数":{"diameter_cm":"鉢の直径（センチメートル、5〜100）","depth_cm":"鉢の深さ（センチメートル、3〜100）"},
#  "戻り値":{"liters":"土の量（リットル、小数第一位の float）"},
#  "エラー":"直径または深さが数値でない、有限でない、または範囲外の時は ValueError"}
def pot_soil_liters(diameter_cm, depth_cm):
    diameter = _exact_length(diameter_cm, "直径", _MIN_DIAMETER, _MAX_DIAMETER)
    depth = _exact_length(depth_cm, "深さ", _MIN_DEPTH, _MAX_DEPTH)

    # 土の量 = 半径 × 半径 × 円周率 × 深さ ÷ 1000 × 0.9（立方センチメートルからリットルへ）
    radius = diameter / 2
    volume_cm3 = radius * radius * _PI * depth
    liters = volume_cm3 / 1000 * _SOIL_RATE

    # 小数第一位を切り上げる（少しでも余る分は必ず含める）
    return float(liters.quantize(Decimal("0.1"), rounding=ROUND_CEILING))
