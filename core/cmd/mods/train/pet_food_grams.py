# 判断: 体重の 0.75 乗は浮動小数で計算し、最後の量だけを 0.5 以上で切り上げる四捨五入にする。
# 係数は子犬 2.0、成犬 1.6、シニア 1.2 とする（設計書の値）。外部への通信・ファイルI/Oは行わない。
import math
from fractions import Fraction

# 年齢の区分ごとの係数（安静時の熱量に掛ける）
_AGE_FACTOR = {"子犬": 2.0, "成犬": 1.6, "シニア": 1.2}

# 表示に付ける単位
UNIT = "グラム"


# {"責務":{"_exact_number":"値が int または float で有限であることを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"Fraction":"確かめた値を正確な有理数にしたもの"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _exact_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数で指定してください")
    return Fraction(repr(value))


# {"責務":{"pet_food_grams":"犬の体重・年齢の区分・フードの熱量から、一日の量（グラム、整数）を求める"},
#  "処理":["体重を 0.5〜90 キログラムの数として確かめる","年齢の区分を確かめる","熱量を 100〜600 キロカロリーの数として確かめる","安静時の熱量 = 70 × 体重の 0.75 乗を求める","安静時の熱量に年齢の係数を掛け、百グラムあたりの熱量で割って 100 を掛ける","整数に四捨五入する"],
#  "引数":{"weight_kg":"犬の体重（キログラム、0.5〜90）","age":"年齢の区分（子犬・成犬・シニア）","kcal_per_100g":"百グラムあたりの熱量（キロカロリー、100〜600）"},
#  "戻り値":{"grams":"一日の量（グラム、整数）"},
#  "エラー":"体重・熱量が範囲外、年齢の区分が不明、または数値でない時は ValueError"}
def pet_food_grams(weight_kg, age, kcal_per_100g):
    # 体重を範囲内の数として確かめる
    weight = _exact_number(weight_kg, "体重")
    if weight < Fraction(1, 2) or weight > 90:
        raise ValueError("体重は 0.5〜90 キログラムにしてください")

    # 年齢の区分は表にあるものだけ受け付ける
    if not isinstance(age, str) or age not in _AGE_FACTOR:
        raise ValueError("年齢の区分は 子犬・成犬・シニア のどれかにしてください")

    # フードの熱量を範囲内の数として確かめる
    kcal = _exact_number(kcal_per_100g, "熱量")
    if kcal < 100 or kcal > 600:
        raise ValueError("熱量は 100〜600 キロカロリーにしてください")

    # 安静時の熱量（キロカロリー）= 70 × 体重の 0.75 乗
    resting_kcal = 70 * float(weight) ** 0.75

    # 量（グラム）= 安静時の熱量 × 係数 ÷ 百グラムあたりの熱量 × 100
    grams = resting_kcal * _AGE_FACTOR[age] / float(kcal) * 100

    # 0.5 以上なら切り上げる四捨五入で整数にする
    return math.floor(grams + 0.5)


# {"責務":{"format_grams":"量を表示用の文字列（例: 180グラム）にする"},
#  "処理":["量を整数として確かめる","単位を付けて文字列にする"],
#  "引数":{"grams":"表示する量（グラム、整数）"},
#  "戻り値":{"text":"表示用の文字列"},
#  "エラー":"整数でない時は ValueError"}
def format_grams(grams):
    # 整数でない値は表示しない
    if isinstance(grams, bool) or not isinstance(grams, int):
        raise ValueError("量は整数で指定してください")
    return str(grams) + UNIT
