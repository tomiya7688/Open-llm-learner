# 渡す子どもの人数と予備の割合から、必要なお年玉の袋の数と予備の数を出す（U5022）。純粋な計算だけを行い、外部への通信・保存・ファイル書き込みは行わない。
# 判断（設計書に値が無いため仮に決めた事項）:
#   - 予備の割合は 0 以上 1 以下の小数（例: 0.1 は 10%）として受け取る。
#   - 人数は 0 以上の整数とする（0 人のときは 0 枚）。
#   - 予備は 人数 × 割合 を切り上げて求める。浮動小数の誤差を避けるため Decimal で計算する。
# {"責務":{"module":"子どもの人数と予備の割合から、お年玉の袋の必要数と予備の数を求める"},
#  "処理":["_check_count: 人数が 0 以上の整数か確かめる","_check_ratio: 割合が 0 以上 1 以下の数か確かめる","otoshidama_bags: 予備を切り上げて求め、必要数との和を返す"],
#  "補足":"予備 = 切り上げ（人数 × 割合）、必要な数 = 人数 + 予備。単位は枚。"}
import math
from decimal import Decimal


# {"責務":{"_check_count":"人数が bool を除く 0 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","0 未満でないか確かめる"],
#  "引数":{"value":"確かめる人数"},
#  "戻り値":{"value":"確かめた人数（そのまま返す）"},
#  "エラー":"整数でない、または負の時は ValueError"}
def _check_count(value):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("人数は整数で指定してください")
    if value < 0:
        raise ValueError("人数は 0 以上にしてください")
    return value


# {"責務":{"_check_ratio":"予備の割合が有限な数で、0 以上 1 以下か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","0 以上 1 以下か確かめる"],
#  "引数":{"value":"確かめる割合"},
#  "戻り値":{"value":"確かめた割合（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_ratio(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("予備の割合は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("予備の割合は有限の数にしてください")
    if value < 0 or value > 1:
        raise ValueError("予備の割合は 0 以上 1 以下にしてください")
    return value


# {"責務":{"otoshidama_bags":"人数と予備の割合から、必要な袋の数と予備の数（枚）を求める"},
#  "処理":["人数と割合を確かめる","人数 × 割合 を Decimal で求めて切り上げ、予備の数にする","人数と予備の和を必要な数にする"],
#  "引数":{"children":"渡す子どもの人数（0 以上の整数）","reserve_ratio":"予備の割合（0 以上 1 以下の小数）"},
#  "戻り値":{"必要な数":"必要な袋の数（枚、整数）","予備":"予備の袋の数（枚、整数）"},
#  "エラー":"人数が整数でない、負の時、または割合が数値でない・範囲外の時は ValueError"}
def otoshidama_bags(children, reserve_ratio):
    _check_count(children)
    _check_ratio(reserve_ratio)

    # Decimal(repr(...)) で割合の二進の誤差を持ち込まずに掛け算する
    exact = Decimal(repr(reserve_ratio)) * children
    reserve = math.ceil(exact)

    return {"必要な数": children + reserve, "予備": reserve}
