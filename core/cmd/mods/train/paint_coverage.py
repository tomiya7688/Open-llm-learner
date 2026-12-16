# 塗料の必要な缶数を求める（U4625）。塗る面積（m²）・塗り重ねの回数・一缶で塗れる面積（m²）を引数で受け取り、缶の数を返す。
# 外部への通信・保存は行わない。缶の数は切り上げて整数で返す。
# {"責務":{"module":"面積と回数の積を一缶の面積で割り、必要な缶の数を切り上げて求める"},
#  "処理":["_check_positive_number: 面積・一缶の面積が 0 より大きい有限の数か確かめる","_check_coats: 塗り重ねの回数が 1 以上の整数か確かめる","paint_cans_needed: 面積と回数の積を一缶の面積で割り、切り上げる"],
#  "補足":"切り上げは Decimal の天井（ROUND_CEILING）で行う。値は推測で補わない。"}
from decimal import Decimal, ROUND_CEILING


# {"責務":{"_check_positive_number":"値が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","NaN と無限大を拒否する","0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # NaN と無限大を拒否する（NaN は自分自身と等しくない）
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value <= 0:
        raise ValueError(name + "は 0 より大きくしてください")
    return value


# {"責務":{"_check_coats":"塗り重ねの回数が 1 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","1 以上か確かめる"],
#  "引数":{"coats":"塗り重ねの回数"},
#  "戻り値":{"coats":"確かめた回数（そのまま返す）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def _check_coats(coats):
    # bool は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(coats, bool) or not isinstance(coats, int):
        raise ValueError("塗り重ねの回数は整数で指定してください")
    if coats < 1:
        raise ValueError("塗り重ねの回数は 1 以上にしてください")
    return coats


# {"責務":{"paint_cans_needed":"塗る面積と回数の積を一缶の面積で割り、必要な缶の数を切り上げて返す"},
#  "処理":["面積・回数・一缶の面積を確かめる","面積と回数の積を求める","積を一缶の面積で割り、切り上げる"],
#  "引数":{"area_m2":"塗る面積（m²、0 より大きい数）","coats":"塗り重ねの回数（1 以上の整数）","area_per_can_m2":"一缶で塗れる面積（m²、0 より大きい数）"},
#  "戻り値":{"cans":"必要な缶の数（整数、切り上げ）"},
#  "エラー":"面積・一缶の面積が 0 以下や不正、または回数が 1 未満の時は ValueError"}
def paint_cans_needed(area_m2, coats, area_per_can_m2):
    _check_positive_number(area_m2, "塗る面積")
    _check_coats(coats)
    _check_positive_number(area_per_can_m2, "一缶で塗れる面積")

    # 浮動小数の誤差を避けるため、文字列経由で Decimal にして割り、天井へ丸める
    total = Decimal(repr(area_m2)) * coats
    cans = total / Decimal(repr(area_per_can_m2))
    return int(cans.to_integral_value(rounding=ROUND_CEILING))
