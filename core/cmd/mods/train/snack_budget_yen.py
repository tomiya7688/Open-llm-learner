# 遠足のおやつの予算を出す（U5524）。人数と一人の予算（円）から、予備を含む合計（円）を求める。
# 外部への通信・保存は行わない。
# 判断: 人数と一人の予算は整数（bool を除く）のみ受け付ける。円の値は整数なので、計算は Decimal で行い、10 円単位の切り上げは整数の範囲で確かめる。
# {"責務":{"module":"人数と一人の予算から、1.1 倍の予備を含む合計を 10 円単位の切り上げで求める"},
#  "処理":["_check_int: 整数で範囲内か確かめる","snack_budget_yen: 人数 × 一人 × 1.1 を 10 円単位に切り上げる"],
#  "補足":"人数は 1〜200 人、一人は 50〜3000 円の範囲に限る。"}
from decimal import Decimal, ROUND_CEILING


# {"責務":{"_check_int":"値が bool でない整数で、下限以上上限以下にあるか確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","範囲内か確かめる"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, low, high, name):
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数で指定してください")
    if not (low <= value <= high):
        raise ValueError(name + "は " + str(low) + " 以上 " + str(high) + " 以下にしてください")
    return value


# {"責務":{"snack_budget_yen":"人数と一人の予算から、予備を含む合計を 10 円単位に切り上げて求め、表示の形を付けて返す"},
#  "処理":["人数を 1〜200、一人を 50〜3000 の整数として確かめる","人数 × 一人 × 1.1 を Decimal で求める","10 で割って切り上げ、10 を掛けて 10 円単位にする","値と単位と表示の文字列を辞書にする"],
#  "引数":{"people":"人数（整数、1〜200）","per_yen":"一人の予算（円、整数、50〜3000）"},
#  "戻り値":{"値":"予算の合計（円、10 円単位の整数）","単位":"円","表示":"例 5500 円"},
#  "エラー":"人数または一人の予算が範囲外、または整数でない時は ValueError"}
def snack_budget_yen(people, per_yen):
    _check_int(people, 1, 200, "人数")
    _check_int(per_yen, 50, 3000, "一人の予算")

    # 人数 × 一人 × 1.1 を Decimal で求める（予備 1.1 倍を含む）
    raw = Decimal(people) * Decimal(per_yen) * Decimal("1.1")

    # 10 円単位に切り上げる（10 で割って切り上げ、10 を掛け戻す）
    units = int((raw / Decimal("10")).to_integral_value(rounding=ROUND_CEILING))
    total = units * 10

    return {"値": total, "単位": "円", "表示": str(total) + " 円"}
