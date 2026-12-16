# 現在の体重と目標の体重と一か月に減らす量から、目標までの日数の目安（切り上げ）を求める（U4610）。
# 一か月は三十日とする。外部への通信・保存は行わない。
# {"責務":{"module":"目標体重までの日数の目安を、体重の差と一か月の減少量から求める"},
#  "処理":["_check_positive_number: 数値であることと範囲を確かめる","days_to_goal_weight: 差を一か月の量で割って日数に直し、切り上げる"],
#  "補足":"目標が現在より重い時と、一か月に減らす量が 0 以下の時は拒否する。差が 0 の時は 0 日を返す。"}
import math
from decimal import Decimal, ROUND_CEILING


# 一か月の日数（設計上の固定値）
DAYS_PER_MONTH = 30


# {"責務":{"_check_positive_number":"値が bool を除く数で、0 より大きく有限であることを確かめる"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または 0 以下の時は ValueError"}
def _check_positive_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"days_to_goal_weight":"目標の体重までの日数の目安を、体重の差を一か月の減少量で割って求め、切り上げて返す"},
#  "処理":["現在と目標の体重、一か月の減少量を確かめる","目標が現在より重くないか確かめる","差に三十日を掛けて一か月の減少量で割る","小数を切り上げて整数にする"],
#  "引数":{"current_kg":"現在の体重（kg、0 より大きい数）","target_kg":"目標の体重（kg、0 より大きい数、現在以下）","per_month_kg":"一か月に減らす量（kg、0 より大きい数）"},
#  "戻り値":{"days":"目標までの日数の目安（切り上げた整数）"},
#  "エラー":"数値でない、範囲外、目標が現在より重い、または減らす量が 0 以下の時は ValueError"}
def days_to_goal_weight(current_kg, target_kg, per_month_kg):
    _check_positive_number(current_kg, "現在の体重")
    _check_positive_number(target_kg, "目標の体重")
    _check_positive_number(per_month_kg, "一か月に減らす量")

    # 目標が現在より重い時は、減量の日数として意味が無いので拒否する
    if target_kg > current_kg:
        raise ValueError("目標の体重は現在の体重以下にしてください")

    # 体重の差に三十日を掛けて一か月の減少量で割り、日数に直す（浮動小数の誤差を避けるため Decimal を使う）
    difference = Decimal(repr(current_kg)) - Decimal(repr(target_kg))
    days = difference * Decimal(DAYS_PER_MONTH) / Decimal(repr(per_month_kg))

    # 日数は端数を切り上げ、整数で返す
    return int(days.to_integral_value(rounding=ROUND_CEILING))
