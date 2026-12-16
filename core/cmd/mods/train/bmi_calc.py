# 身長と体重から BMI と区分を出す（U4502）。身長と体重を引数で受け取り、BMI（小数第一位）と区分を辞書で返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"身長と体重から BMI と日本肥満学会の区分を求める"},
#  "処理":["_check_positive: 身長と体重が正の数か確かめる","bmi_value: BMI を求めて小数第一位に丸め、区分を決める"],
#  "補足":"区分は 18.5 未満を低体重、25 未満を普通体重、30 未満を肥満（1 度）、30 以上を肥満（2 度以上）とする。丸めは四捨五入（ROUND_HALF_UP）で行う。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_positive":"値が数値で、0 より大きいことを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"bmi_value":"身長と体重から BMI を小数第一位で求め、区分を付けて返す"},
#  "処理":["身長と体重を正の数として確かめる","身長を m に直して二乗し、体重を割る","小数第一位に四捨五入する","BMI の値で区分を決める"],
#  "引数":{"height_cm":"身長（cm、正の数）","weight_kg":"体重（kg、正の数）"},
#  "戻り値":{"BMI":"BMI（小数第一位の数値）","区分":"低体重・普通体重・肥満（1 度）・肥満（2 度以上）のいずれか"},
#  "エラー":"身長または体重が 0 以下、数値でない、または有限でない時は ValueError"}
def bmi_value(height_cm, weight_kg):
    _check_positive(height_cm, "身長")
    _check_positive(weight_kg, "体重")

    # 身長を cm から m に直して二乗する
    height_m = height_cm / 100
    raw = weight_kg / (height_m * height_m)

    # 表示用に小数第一位で四捨五入する（浮動小数の誤差を避けるため Decimal を使う）
    rounded = Decimal(repr(raw)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    # 区分は丸める前の値ではなく、表示と同じ小数第一位の値で決める
    if rounded < Decimal("18.5"):
        category = "低体重"
    elif rounded < Decimal("25"):
        category = "普通体重"
    elif rounded < Decimal("30"):
        category = "肥満（1 度）"
    else:
        category = "肥満（2 度以上）"

    return {"BMI": float(rounded), "区分": category}
