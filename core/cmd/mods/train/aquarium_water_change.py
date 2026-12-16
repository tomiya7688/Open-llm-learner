# 水換えの量を求める（U4806）。水槽の容量（リットル）と水換えの割合（％）を引数で受け取り、換える水の量を返す。
# 外部への通信・ファイル書き込み・GPU は使わない純粋な関数。
# 判断（設計書に無い値を仮に決めた）:
#   - 割合は 0 以上 100 以下の数値とする（設計書の受け入れ条件に従う）。
#   - 容量は 0 以上の数値とし、負の値は ValueError にする。
#   - 丸めは小数第一位（0.1 リットル単位）で、四捨五入（ROUND_HALF_UP）とする。
#   - 数値の判定では bool を拒否する（True を 1 として扱わない）。
# {"責務":{"module":"水槽の容量と水換えの割合から換える水の量を求める"},
#  "処理":["_check_number: 入力が有限な数値か、範囲内かを確かめる","aquarium_water_change: 容量に割合を掛け、小数第一位に四捨五入する"],
#  "補足":"判断: 割合は 0〜100、容量は 0 以上。丸めは四捨五入で小数第一位。"}
from decimal import Decimal, ROUND_HALF_UP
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


# {"責務":{"aquarium_water_change":"水槽の容量と水換えの割合から、換える水の量（リットル）を求める"},
#  "処理":["容量を 0 以上、割合を 0〜100 の数値として確かめる","容量に割合を掛けて百で割る","小数第一位に四捨五入する"],
#  "引数":{"capacity_l":"水槽の容量（リットル、0 以上）","percent":"水換えの割合（％、0〜100）"},
#  "戻り値":{"float":"換える水の量（リットル、小数第一位）"},
#  "エラー":"容量が負、割合が 0〜100 の外、または数値でない時は ValueError"}
def aquarium_water_change(capacity_l, percent):
    capacity = _check_number(capacity_l, "容量", 0)
    rate = _check_number(percent, "割合", 0, 100)

    # Decimal を使い、二進数の誤差で四捨五入の結果が変わらないようにする
    amount = Decimal(str(capacity)) * Decimal(str(rate)) / Decimal(100)
    rounded = amount.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
