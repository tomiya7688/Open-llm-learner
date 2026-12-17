# 一日の水分補給の目安を求める（U5319）。体重と運動の時間から目安（リットル）を出す。
# 判断: 表示は「○.○ リットル」の形とする。
# {"責務":{"module":"体重と運動時間から一日の水分補給の目安（リットル）を求める"},
#  "処理":["_check_number: 数値の範囲を検査する","water_intake_liters: 体重×0.03 + 運動÷30×0.35 を小数第一位に四捨五入し、0.5〜6.0 に収める"],
#  "補足":"計算は Decimal で行う。外部への通信・保存は行わない。"}
from decimal import Decimal, ROUND_HALF_UP

LOW_LITERS = Decimal("0.5")
HIGH_LITERS = Decimal("6.0")


# {"責務":{"_check_number":"数値の入力が範囲内か検査し、Decimal にする"},
#  "処理":["bool と数値以外を拒否する","Decimal に変換して下限と上限を検査する"],
#  "引数":{"value":"検査する値","name":"項目名（エラー文に使う）","low":"下限","high":"上限"},
#  "戻り値":{"Decimal":"検査を通った値"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    number = Decimal(str(value))
    if number < low or number > high:
        raise ValueError(f"{name}は{low}以上{high}以下で指定してください")
    return number


# {"責務":{"water_intake_liters":"体重と運動の時間から一日の水分補給の目安（リットル）を求める"},
#  "処理":["体重と運動時間を検査する","体重×0.03 と 運動÷30×0.35 を足す","小数第一位に四捨五入する","0.5〜6.0 の範囲に収める","表示用の文字列を作る"],
#  "引数":{"weight_kg":"体重（キログラム、5〜200）","exercise_min":"運動の時間（分、0〜600）"},
#  "戻り値":{"リットル":"目安（リットル、小数第一位）","表示":"例: 「2.1 リットル」の文字列"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def water_intake_liters(weight_kg, exercise_min):
    weight_kg = _check_number(weight_kg, "体重", 5, 200)
    exercise_min = _check_number(exercise_min, "運動の時間", 0, 600)

    # 基本量（体重ぶん）と運動ぶんを足す
    liters = weight_kg * Decimal("0.03") + exercise_min / 30 * Decimal("0.35")
    liters = liters.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    # 極端な値に備えて、目安を 0.5〜6.0 の範囲に収める
    liters = min(max(liters, LOW_LITERS), HIGH_LITERS)

    return {"リットル": float(liters), "表示": f"{liters} リットル"}
