# 炭の必要量を求める（U5509）。人数と時間から炭の量（キログラム）を小数第一位で返す。
# 外部への通信・保存は行わない。純粋な関数。
# 判断: 戻り値は小数第一位の float（単位は kg）。切り上げ（ROUND_CEILING）で求める。
# {"責務":{"module":"人数と時間から炭の必要量（kg）を小数第一位の切り上げで求める"},
#  "処理":["_check_int: 人数と時間が整数で範囲の中か確かめる","charcoal_kilograms: 量 = 人数 × 時間 × 0.15 を小数第一位に切り上げる"],
#  "補足":"切り上げは Decimal の ROUND_CEILING で行い、浮動小数点の誤差で値が増えないようにする。"}
from decimal import Decimal, ROUND_CEILING

# 判断: 人数は 1〜50、時間は 1〜12 とする（設計書の範囲）
_PEOPLE_MIN = 1
_PEOPLE_MAX = 50
_HOURS_MIN = 1
_HOURS_MAX = 12
# 1 人 1 時間あたりの炭の量（kg）
_KG_PER_PERSON_HOUR = Decimal("0.15")


# {"責務":{"_check_int":"値が整数で、指定の範囲に入っているかを確かめる"},
#  "処理":["bool を除く整数であるか確かめる","範囲の外なら拒否する"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, low, high, name):
    # bool は int の一種だが、真偽値を数として受け取らない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name}は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"charcoal_kilograms":"人数と時間から炭の必要量（kg）を小数第一位の切り上げで求める"},
#  "処理":["人数と時間を範囲の中で確かめる","人数 × 時間 × 0.15 を計算する","小数第一位に切り上げる"],
#  "引数":{"people":"人数（整数、1〜50）","hours":"時間（整数、1〜12）"},
#  "戻り値":{"kilograms":"炭の量（kg、小数第一位の float）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def charcoal_kilograms(people, hours):
    people = _check_int(people, _PEOPLE_MIN, _PEOPLE_MAX, "人数")
    hours = _check_int(hours, _HOURS_MIN, _HOURS_MAX, "時間")

    # Decimal で掛け算し、小数第一位まで切り上げる
    raw = Decimal(people) * Decimal(hours) * _KG_PER_PERSON_HOUR
    rounded = raw.quantize(Decimal("0.1"), rounding=ROUND_CEILING)
    return float(rounded)
