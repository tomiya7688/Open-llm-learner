# 前の歯数と後ろの歯数からギア比（小数第二位）を求める（U4608）。
# 外部への通信・保存は行わない。
# {"責務":{"module":"自転車の前後の歯数からギア比を求める"},
#  "処理":["_check_teeth: 歯数が 1 以上の整数か確かめる","gear_ratio_value: 前を後ろで割り、小数第二位に丸める"],
#  "補足":"丸めは四捨五入（ROUND_HALF_UP）で行う。Decimal を使い浮動小数の誤差を避ける。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_teeth":"歯数が bool を除く 1 以上の整数であることを確かめる"},
#  "処理":["bool を除く int か確かめる","1 以上か確かめる"],
#  "引数":{"teeth":"確かめる歯数","name":"エラー文に出す項目名"},
#  "戻り値":{"teeth":"確かめた歯数（そのまま返す）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def _check_teeth(teeth, name):
    if isinstance(teeth, bool) or not isinstance(teeth, int):
        raise ValueError(name + "は整数で指定してください")
    if teeth < 1:
        raise ValueError(name + "は 1 以上にしてください")
    return teeth


# {"責務":{"gear_ratio_value":"前の歯数を後ろの歯数で割り、ギア比を小数第二位で返す"},
#  "処理":["前と後ろの歯数を確かめる","前を後ろで割る","小数第二位に四捨五入して返す"],
#  "引数":{"front_teeth":"前の歯数（枚、1 以上の整数）","rear_teeth":"後ろの歯数（枚、1 以上の整数）"},
#  "戻り値":{"ratio":"ギア比（小数第二位の数値）"},
#  "エラー":"歯数が整数でない、または 1 未満の時は ValueError"}
def gear_ratio_value(front_teeth, rear_teeth):
    _check_teeth(front_teeth, "前の歯数")
    _check_teeth(rear_teeth, "後ろの歯数")

    # 前を後ろで割り、表示用に小数第二位で四捨五入する
    raw = Decimal(front_teeth) / Decimal(rear_teeth)
    return float(raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
