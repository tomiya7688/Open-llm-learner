# 水槽の水の入れ替え量（リットル）を求める（U5416）。幅・奥行き・高さ（センチメートル）と入れ替える割合（パーセント）を受け取り、水の量を返す。
# 外部への通信・ファイル I/O は行わない純粋な関数。
# 判断（設計書に無い具体値）: 数値以外・bool・NaN・無限大は ValueError とする。
from decimal import Decimal, ROUND_HALF_UP
import math


# {"責務":{"_check_number":"引数が bool でない有限の数値で、指定の範囲内かを確かめる"},
#  "処理":["bool・文字列などの数値でない値を拒否する","NaN と無限大を拒否する","下限未満または上限超えを拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値"},
#  "戻り値":{"value":"確かめた値（そのままの数値）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    # bool は int の仲間だが、寸法や割合としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数値で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"aquarium_change_liters":"水槽の寸法と入れ替える割合から、入れ替える水の量（リットル）を求める"},
#  "処理":["寸法を 1〜300 センチメートル、割合を 1〜100 パーセントとして確かめる","幅・奥行き・高さ・割合を掛けて 100 と 1000 で割り、リットルにする","小数第一位に四捨五入する"],
#  "引数":{"width_cm":"水槽の幅（センチメートル、1〜300）","depth_cm":"水槽の奥行き（センチメートル、1〜300）","height_cm":"水槽の高さ（センチメートル、1〜300）","percent":"入れ替える割合（パーセント、1〜100）"},
#  "戻り値":{"liters":"入れ替える水の量（リットル、小数第一位の浮動小数点数）"},
#  "エラー":"寸法または割合が範囲外、または数値でない時は ValueError",
#  "補足":["式: 水の量 = 幅 × 奥行き × 高さ × 割合 ÷ 100 ÷ 1000 を小数第一位に四捨五入する","二進数の誤差を避けるため、文字列経由の Decimal で計算する"]}
def aquarium_change_liters(width_cm, depth_cm, height_cm, percent):
    # 各引数を範囲の中で確かめる
    width = _check_number(width_cm, "幅", 1, 300)
    depth = _check_number(depth_cm, "奥行き", 1, 300)
    height = _check_number(height_cm, "高さ", 1, 300)
    rate = _check_number(percent, "割合", 1, 100)

    # 寸法と割合を掛け、100 と 1000 で割ってリットルにする
    liters = (
        Decimal(str(width))
        * Decimal(str(depth))
        * Decimal(str(height))
        * Decimal(str(rate))
        / Decimal(100)
        / Decimal(1000)
    )
    # 小数第一位に四捨五入して返す
    return float(liters.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
