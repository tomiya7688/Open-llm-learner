#!/usr/bin/env python3
# 猫の一日の餌の量と、一回分の量を求める純粋な計算。外部接続・ファイル入出力・GPU は使わない。
# 設計書に具体値が無いため、次の値を仮に決めた（後で設計書へ反映する）。これは目安であり、獣医師の指示の代わりではない。
#   - 年齢の区分ごとの係数（体重 1 kg あたりの一日の量、グラム）と一日の回数:
#     kitten（子猫）50 グラム・4 回、adult（成猫）40 グラム・2 回、senior（老猫）35 グラム・2 回
#   - 体重: 0.5 kg 以上 20.0 kg 以下
#   - 一日の量は体重に係数を掛けて四捨五入で整数グラム、一回分は一日の量を回数で割って四捨五入で整数グラムにする
#   - 四捨五入は ROUND_HALF_UP。十進数で計算し、浮動小数点の誤差を避ける
# {"責務":{"cat_food_daily":"猫の体重と年齢の区分から、一日の餌の量と一回分の量（グラム）を求める"},
#  "処理":["入力を検査する","年齢の区分から係数と回数を選ぶ","体重に係数を掛けて一日の量を求める","一日の量を回数で割って一回分を求める","表示用の文字列を作る"],
#  "引数":[],"戻り値":[],"副作用":{}}
from decimal import Decimal, ROUND_HALF_UP

# 年齢の区分ごとの（体重 1 kg あたりの一日の量（グラム）、一日の回数）
FOOD_PLAN_BY_AGE = {"kitten": (50, 4), "adult": (40, 2), "senior": (35, 2)}
# 体重（kg）の許容範囲
WEIGHT_MIN_KG = 0.5
WEIGHT_MAX_KG = 20.0


# {"責務":{"_check_weight":"体重が許容範囲の数値であることを検査する"},"処理":["bool を除外して数値か確かめる","範囲内か確かめる"],"引数":{"weight_kg":"体重（キログラム）"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"数値でない、または範囲外の時"},"補足":["真偽値は数値として扱わない"]}
def _check_weight(weight_kg):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
        raise ValueError("weight_kg は数値で指定してください")
    if not (WEIGHT_MIN_KG <= weight_kg <= WEIGHT_MAX_KG):
        raise ValueError("weight_kg は 0.5 以上 20.0 以下で指定してください")


# {"責務":{"cat_food_daily":"猫の体重と年齢の区分から、一日の餌の量と一回分の量（グラム）を求める"},"処理":["体重を検査する","年齢の区分を検査する","係数と回数を選ぶ","体重に係数を掛けて四捨五入で一日の量にする","一日の量を回数で割り四捨五入で一回分にする","表示用の文字列を作る"],"引数":{"weight_kg":"体重（キログラム、0.5 以上 20.0 以下）","age_group":"年齢の区分（kitten・adult・senior のいずれか）"},"戻り値":{"daily_grams":"一日の量（グラム、整数）","meal_count":"一日の回数（整数）","per_meal_grams":"一回分の量（グラム、整数）","display":"表示用の文字列"},"副作用":{},"エラー":{"ValueError":"年齢の区分が未知、または体重が数値でない・範囲外の時"},"補足":["一回分は四捨五入のため、回数倍しても一日の量と数グラムずれることがある"]}
def cat_food_daily(weight_kg, age_group):
    # 未知の年齢の区分は係数を決められないので拒否する
    if age_group not in FOOD_PLAN_BY_AGE:
        raise ValueError("age_group は kitten・adult・senior のいずれかで指定してください")
    _check_weight(weight_kg)
    # 年齢の区分から、体重 1 kg あたりの量と一日の回数を選ぶ
    grams_per_kg, meal_count = FOOD_PLAN_BY_AGE[age_group]
    # 体重に係数を掛け、四捨五入で整数グラムにする
    daily = Decimal(str(weight_kg)) * grams_per_kg
    daily_grams = int(daily.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    # 一日の量を回数で割り、四捨五入で一回分の整数グラムにする
    per_meal = (Decimal(daily_grams) / meal_count).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    per_meal_grams = int(per_meal)
    # 表示用の文字列を作る
    display = f"一日 {daily_grams} グラム・{meal_count} 回（一回 {per_meal_grams} グラム）"
    return {
        "daily_grams": daily_grams,
        "meal_count": meal_count,
        "per_meal_grams": per_meal_grams,
        "display": display,
    }
