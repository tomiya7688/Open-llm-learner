# 離乳食の一回の量と一日の回数を出す（U5008）。月齢と体重を引数で受け取り、一回の量（グラム）と一日の回数を辞書で返す。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"月齢と体重から離乳食の一回の量と一日の回数を求める"},
#  "処理":["_check_real: 数値で有限か確かめる","_band_of: 月齢の区分を決め、係数と回数を取る","baby_food_portion: 体重に係数を掛けて一回の量を求める"],
#  "補足":"判断: 本節に係数と回数の表が無いため、次の値を仮に決める。5〜6 か月は係数 2.0 g/kg・1 日 1 回、7〜8 か月は 4.0 g/kg・2 回、9〜18 か月は 6.0 g/kg・3 回。対象は 5〜18 か月、体重は 1〜30 kg。医療的な量の根拠ではないので、利用前に専門資料で確かめること。"}
import math


# {"責務":{"_check_real":"値が bool を除く数値で有限かを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_real(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    return value


# {"責務":{"_band_of":"月齢から区分の係数（g/kg）と一日の回数を決める"},
#  "処理":["5〜6 か月、7〜8 か月、9〜18 か月のどれかを決める","区分の係数と回数を返す"],
#  "引数":{"age_months":"月齢（5 以上 18 以下の整数）"},
#  "戻り値":{"係数":"体重 1 kg あたりの一回の量（g/kg）","回数":"一日の回数"},
#  "エラー":"月齢が 5 未満または 18 を超える時は ValueError"}
def _band_of(age_months):
    # 区分の境界は仮に決めた値（ファイル先頭の補足を参照）
    if age_months <= 6:
        return 2.0, 1
    if age_months <= 8:
        return 4.0, 2
    return 6.0, 3


# {"責務":{"baby_food_portion":"月齢と体重から一回の量（グラム）と一日の回数を求めて返す"},
#  "処理":["月齢と体重を確かめる","_band_of で係数と回数を取る","体重に係数を掛けて一回の量を求め、小数第一位に丸める"],
#  "引数":{"age_months":"月齢（5 以上 18 以下の整数）","weight_kg":"体重（キログラム、1 以上 30 以下）"},
#  "戻り値":{"一回の量":"一回の量（グラム、小数第一位）","一日の回数":"一日の回数（整数）"},
#  "エラー":"月齢が整数でないか範囲外、体重が範囲外、または数値でない時は ValueError"}
def baby_food_portion(age_months, weight_kg):
    # 月齢は 5〜18 の整数だけを受け付ける
    if isinstance(age_months, bool) or not isinstance(age_months, int):
        raise ValueError("月齢は整数で指定してください")
    if not 5 <= age_months <= 18:
        raise ValueError("月齢は 5 以上 18 以下にしてください")
    _check_real(weight_kg, "体重")
    if not 1 <= weight_kg <= 30:
        raise ValueError("体重は 1 以上 30 以下の kg にしてください")

    coefficient, meals = _band_of(age_months)

    # 一回の量は体重に区分の係数を掛けて求め、小数第一位に丸める
    portion = round(weight_kg * coefficient, 1)

    return {"一回の量": portion, "一日の回数": meals}
