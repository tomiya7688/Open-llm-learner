# 検品の抜き取り数を求める（U4808）。ロットの数と抜き取りの割合（％）を受け取り、検査する数を返す。
# 外部への通信・ファイル書き込み・GPU は使わない純粋な関数。
# 判断（設計書に無い値を仮に決めた）:
#   - ロットは 0 以上の整数とし、小数や負の値は ValueError にする。
#   - 割合は 0 以上 100 以下の数値とする。
#   - ロットが 0 の時は 0 を返す。ロットが 1 以上なら、割合が 0 でも検査数は 1 以上にする（設計書の「一以上」に従う）。
#   - 切り上げは整数の計算で行い、二進数の誤差で結果が変わらないようにする。
# {"責務":{"module":"ロットの数と抜き取りの割合から検査する数を求める"},
#  "処理":["_check_number: 数値・範囲を確かめる","sampling_plan_count: ロットが 0 なら 0、それ以外は割合を掛けて切り上げ、一以上にする"],
#  "補足":"判断: ロットは 0 以上の整数、割合は 0〜100。ロットが 1 以上なら検査数は必ず 1 以上。"}
from decimal import Decimal
import math


# {"責務":{"_check_number":"引数が bool でない有限の数値で、指定の範囲内かを確かめる"},
#  "処理":["bool・文字列などの数値でない値を拒否する","NaN と無限大を拒否する","下限または上限の外を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値（None なら上限なし）"},
#  "戻り値":{"float":"確かめた値を浮動小数点数にしたもの"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high=None):
    # bool は int の仲間だが、数量としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数値で指定してください")
    if value < low or (high is not None and value > high):
        raise ValueError(f"{name} の範囲が不正です")
    return float(value)


# {"責務":{"sampling_plan_count":"ロットの数と抜き取りの割合から、検査する数（切り上げ）を求める"},
#  "処理":["ロットを 0 以上の整数として確かめる","割合を 0〜100 の数値として確かめる","ロットが 0 なら 0 を返す","ロットに割合を掛けて百で割り、切り上げる","検査数を一以上にする"],
#  "引数":{"lot":"ロットの数（0 以上の整数）","percent":"抜き取りの割合（％、0〜100）"},
#  "戻り値":{"int":"検査する数（ロットが 1 以上なら 1 以上）"},
#  "エラー":"ロットが 0 以上の整数でない、割合が 0〜100 の外、または数値でない時は ValueError"}
def sampling_plan_count(lot, percent):
    # ロットは数えるものなので、小数や bool は拒否する
    if isinstance(lot, bool) or not isinstance(lot, int):
        raise ValueError("ロットは整数で指定してください")
    if lot < 0:
        raise ValueError("ロットは 0 以上で指定してください")
    _check_number(percent, "割合", 0, 100)

    # ロットが 0 なら検査する物がないので 0 を返す
    if lot == 0:
        return 0

    # Decimal で割合を掛け、切り上げて整数にする
    product = Decimal(lot) * Decimal(str(float(percent))) / Decimal(100)
    count = math.ceil(product)
    # 割合が 0 でも、ロットが 1 以上なら一つは検査する
    return max(1, count)
