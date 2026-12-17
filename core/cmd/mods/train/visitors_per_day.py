# 展示会の一日の来場者数を求める（U5420）。一度に入れる人数・一人の滞在（分）・開場の時間を受け取り、来場者数を返す。
# 外部への通信・ファイル I/O は行わない純粋な関数。
# 判断（設計書に無い具体値）: 入場の人数と滞在の分は整数のみ、開場の時間は数値（小数可）とし、数値以外・bool・NaN・無限大は ValueError とする。
from decimal import Decimal, ROUND_FLOOR
import math


# {"責務":{"_check_int":"引数が bool でない整数で、指定の範囲内かを確かめる"},
#  "処理":["bool・小数・文字列などの整数でない値を拒否する","下限未満または上限超えを拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, name, low, high):
    # bool は int の仲間だが、人数や分としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"_check_number":"引数が bool でない有限の数値で、指定の範囲内かを確かめる"},
#  "処理":["bool・文字列などの数値でない値を拒否する","NaN と無限大を拒否する","下限未満または上限超えを拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値"},
#  "戻り値":{"value":"確かめた値（そのままの数値）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    # bool は数量として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数値で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"visitors_per_day":"入場の人数・滞在の分・開場の時間から、一日の来場者数（人）を切り捨てで求める"},
#  "処理":["入場の人数を 1〜5000、滞在を 5〜600 分、開場を 1〜24 時間として確かめる","人数 × 時間 × 60 を滞在の分で割る","小数を切り捨てて整数にする"],
#  "引数":{"entrants":"一度に入れる人数（1〜5000）","stay_minutes":"一人の滞在（分、5〜600）","open_hours":"開場の時間（時間、1〜24）"},
#  "戻り値":{"visitors":"一日の来場者数（人、整数）"},
#  "エラー":"いずれかが範囲外、または型が合わない時は ValueError",
#  "補足":["式: 来場者 = 切り捨て（入場の人数 × 開場の時間 × 60 ÷ 滞在の分）","文字列経由の Decimal で計算し、二進数の誤差で切り捨ての結果が変わらないようにする"]}
def visitors_per_day(entrants, stay_minutes, open_hours):
    # 各引数を範囲の中で確かめる
    people = _check_int(entrants, "入場の人数", 1, 5000)
    stay = _check_int(stay_minutes, "滞在", 5, 600)
    hours = _check_number(open_hours, "開場の時間", 1, 24)

    # 人数 × 時間 × 60 を滞在の分で割り、小数を切り捨てる
    value = Decimal(str(hours)) * people * 60 / Decimal(stay)
    return int(value.to_integral_value(rounding=ROUND_FLOOR))
