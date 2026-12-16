# 家賃が手取りに占める割合を求める（U4708）。家賃と手取りの額を引数で受け取り、百分率を返す。
# 外部への通信・保存は行わない。丸めは十進数で行い、二進小数の誤差を避ける。
# 判断（設計書に無い値を仮に決めた点）:
#   - 家賃は 0 以上の整数（円）、手取りは 1 以上の整数（円）に限る。手取りが 0 以下は拒否する。
#   - 丸めは小数第一位までとし、0.05 は切り上げる（四捨五入）。
# {"責務":{"module":"家賃と手取りから、手取りに占める家賃の割合（％）を小数第一位に丸めて求める"},
#  "処理":["_check_amount: 円の額が整数で、下限以上か確かめる","rent_ratio_percent: 家賃を手取りで割って百分率にし、小数第一位に四捨五入する"],
#  "補足":"家賃が手取りより大きければ 100 を超える値を返す。"}
from decimal import ROUND_HALF_UP, Decimal


# {"責務":{"_check_amount":"円の額が整数で、指定の下限以上か確かめ、そうでなければ拒否する"},
#  "処理":["bool を除く整数か確かめる","下限より小さければ拒否する"],
#  "引数":{"value":"円の額","minimum":"許される最小の値（整数）","name":"エラー文に使う項目名"},
#  "戻り値":{"なし":"検査だけを行い、値を返さない"},
#  "エラー":"整数でない、bool、または下限未満の時は ValueError"}
def _check_amount(value, minimum, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数（円）で指定してください")
    if value < minimum:
        raise ValueError(name + "は " + str(minimum) + " 以上で指定してください")


# {"責務":{"rent_ratio_percent":"家賃を手取りで割り、手取りに占める割合（％）を小数第一位に四捨五入して求める"},
#  "処理":["家賃と手取りを検査する（手取りは 1 以上）","家賃を手取りで割って 100 を掛ける（十進数で計算）","小数第一位に四捨五入する"],
#  "引数":{"rent":"家賃（円、0 以上の整数）","take_home":"手取りの額（円、1 以上の整数）"},
#  "戻り値":{"割合":"家賃が手取りに占める割合（％、小数第一位まで）"},
#  "エラー":"家賃や手取りが整数でない、範囲の外の時は ValueError"}
def rent_ratio_percent(rent, take_home):
    _check_amount(rent, 0, "家賃")
    _check_amount(take_home, 1, "手取り")

    # 十進数で割り算をし、小数第一位に四捨五入する
    ratio = Decimal(rent) * 100 / Decimal(take_home)
    return float(ratio.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
