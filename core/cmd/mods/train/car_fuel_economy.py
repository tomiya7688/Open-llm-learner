# 走行距離と給油量から燃費を求める（U4602）。走行距離と給油量を引数で受け取り、燃費（km/L、小数第一位）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"走行距離と給油量から燃費（km/L）を求める"},
#  "処理":["_check_number: 数値で有限か確かめる","_check_non_negative: 0 以上か確かめる","fuel_economy_km_per_l: 距離を給油量で割り、小数第一位に丸める"],
#  "補足":"丸めは四捨五入（ROUND_HALF_UP）で行う。浮動小数の誤差を避けるため Decimal を使う。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が数値で有限であることを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数で指定してください")
    return value


# {"責務":{"_check_non_negative":"値が 0 以上であることを確かめ、負なら拒否する"},
#  "処理":["_check_number で数値として確かめる","0 未満なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または負の時は ValueError"}
def _check_non_negative(value, name):
    _check_number(value, name)
    if value < 0:
        raise ValueError(name + "は 0 以上で指定してください")
    return value


# {"責務":{"fuel_economy_km_per_l":"走行距離を給油量で割って燃費を求め、小数第一位に丸めて返す"},
#  "処理":["走行距離を 0 以上の数として確かめる","給油量を 0 より大きい数として確かめる","距離を給油量で割る","小数第一位に四捨五入する"],
#  "引数":{"distance_km":"走行距離（km、0 以上）","fuel_l":"給油量（L、0 より大きい）"},
#  "戻り値":{"km_per_l":"燃費（km/L、小数第一位の数値）"},
#  "エラー":"距離が負、給油量が 0 以下、または数値でない・有限でない時は ValueError"}
def fuel_economy_km_per_l(distance_km, fuel_l):
    _check_non_negative(distance_km, "走行距離")
    # 給油量は 0 で割れないよう 0 より大きいことを求める
    _check_number(fuel_l, "給油量")
    if fuel_l <= 0:
        raise ValueError("給油量は 0 より大きい数で指定してください")

    # 浮動小数の誤差を避けるため、文字列経由で Decimal にして割る
    raw = Decimal(repr(distance_km)) / Decimal(repr(fuel_l))

    # 表示用に小数第一位で四捨五入する
    return float(raw.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
