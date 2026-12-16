# 糖度から足す砂糖の量を求める（U4524）。果物の重さ・現在の糖度・目標の糖度を引数で受け取り、砂糖の量（g）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"果物の重さと糖度の差から、足す砂糖の量を求める"},
#  "処理":["_check_number: 数値として有効か確かめる","sugar_grams: 目標と現在の差に重さを掛け、糖度の単位（%）を割合に直す"],
#  "補足":"この式は設計書の記述どおり、重さに糖度の差を掛けて百で割る簡易式である。砂糖を足した後の希釈は考慮しない。"}
import math


# {"責務":{"_check_number":"値が有限の実数（bool を除く）か確かめ、違えば拒否する"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"float":"確かめた値を float にしたもの"},
#  "エラー":"数値でない、bool、nan、無限大の時は ValueError"}
def _check_number(value, name):
    # True や False は数値として扱わず、推測せずに拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数で指定してください")
    return float(value)


# {"責務":{"sugar_grams":"果物の重さと糖度の差から、足す砂糖の量（g）を求める"},
#  "処理":["重さを数値として確かめ、0 以上か確かめる","現在と目標の糖度を数値として確かめ、0 以上 100 以下か確かめる","目標が現在より低ければ拒否する","重さに目標と現在の差を掛け、百で割る"],
#  "引数":{"weight_g":"果物の重さ（g、0 以上）","current_brix":"現在の糖度（%、0 以上 100 以下）","target_brix":"目標の糖度（%、0 以上 100 以下）"},
#  "戻り値":{"float":"足す砂糖の量（g）"},
#  "エラー":"数値でない、有限でない、範囲外、または目標が現在より低い時は ValueError"}
def sugar_grams(weight_g, current_brix, target_brix):
    weight = _check_number(weight_g, "果物の重さ")
    current = _check_number(current_brix, "現在の糖度")
    target = _check_number(target_brix, "目標の糖度")
    if weight < 0:
        raise ValueError("果物の重さは 0 以上で指定してください")
    if not (0 <= current <= 100) or not (0 <= target <= 100):
        raise ValueError("糖度は 0 以上 100 以下で指定してください")
    if target < current:
        raise ValueError("目標の糖度は現在の糖度以上で指定してください")

    # 糖度は百分率なので、差を百で割って割合に直してから重さに掛ける
    return weight * (target - current) / 100
