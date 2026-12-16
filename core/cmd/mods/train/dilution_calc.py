#!/usr/bin/env python3
# 原液を水で薄めるときの原液の量と水の量を求める純粋な関数。外部接続はしない。
# {"責務":{"dilution_calc":"原液の濃度・目標の濃度・全体の量から、原液の量と水の量を求める"},
#  "処理":["各値が正の数かを確かめる","目標の濃度が原液の濃度を超えないかを確かめる","原液の量を 全体の量 × 目標 ÷ 原液 で求める","水の量を 全体の量 − 原液の量 で求める"],
#  "引数":{"stock_conc":"原液の濃度","target_conc":"目標の濃度","total_volume":"全体の量"},
#  "戻り値":"{\"原液\": 原液の量, \"水\": 水の量}",
#  "副作用":{}}

from fractions import Fraction


def _positive(value, name):
    # {"責務":{"_positive":"値が正の数（真偽値を除く）かを確かめる"},"引数":{"value":"確かめる値","name":"エラー表示用の名前"},"戻り値":"Fraction に変換した値","エラー":"数でない、正でない場合は ValueError","副作用":{}}
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " は数で与えてください")
    # 浮動小数点の誤差を避けるため、有理数として扱う
    frac = Fraction(value)
    if frac <= 0:
        raise ValueError(name + " は正の数にしてください")
    return frac


def dilution_amount(stock_conc, target_conc, total_volume):
    # {"責務":{"dilution_amount":"薄める液の原液の量と水の量を求める"},"処理":["三つの値が正の数かを確かめる","目標の濃度が原液の濃度を超えていないかを確かめる","原液の量と水の量を求める"],"引数":{"stock_conc":"原液の濃度（正の数）","target_conc":"目標の濃度（正の数）","total_volume":"全体の量（正の数）"},"戻り値":"{\"原液\": 原液の量（浮動小数点）, \"水\": 水の量（浮動小数点）}","エラー":"数でない、正でない、目標が原液を超える場合は ValueError","副作用":{}}
    stock = _positive(stock_conc, "原液の濃度")
    target = _positive(target_conc, "目標の濃度")
    total = _positive(total_volume, "全体の量")
    # 目標が原液より濃い場合は薄めて作れないので例外にする
    if target > stock:
        raise ValueError("目標の濃度が原液の濃度を超えています")
    # 原液の量は 全体 × 目標 ÷ 原液 で求める
    stock_volume = total * target / stock
    # 残りは水の量
    water = total - stock_volume
    return {"原液": float(stock_volume), "水": float(water)}
