# 年齢から最大心拍数と運動の目安の範囲（拍/分）を出す（U4622）。年齢と目安の割合（下限・上限）を引数で受け取り、辞書で返す。
# 外部への通信・保存は行わない。目安の割合は設計に値が無いため、呼び出し側が渡す。
# {"責務":{"module":"二百二十から年齢を引いて最大心拍数を求め、割合で運動の目安の範囲を出す"},
#  "処理":["_check_age: 年齢が 10 から 100 の整数か確かめる","_check_ratio: 割合が 0 より大きく 1 以下の数か確かめる","heart_rate_zones: 最大心拍数と範囲を求め、整数に丸める"],
#  "補足":"丸めは四捨五入（ROUND_HALF_UP）で整数にする。割合の値は推測で補わない。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_age":"年齢が 10 から 100 の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","10 以上 100 以下か確かめる"],
#  "引数":{"age":"年齢（歳）"},
#  "戻り値":{"age":"確かめた年齢（そのまま返す）"},
#  "エラー":"整数でない、または 10 から 100 の外の時は ValueError"}
def _check_age(age):
    # bool は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(age, bool) or not isinstance(age, int):
        raise ValueError("年齢は整数で指定してください")
    if age < 10 or age > 100:
        raise ValueError("年齢は 10 から 100 の整数にしてください")
    return age


# {"責務":{"_check_ratio":"割合が 0 より大きく 1 以下の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きく 1 以下か確かめる"],
#  "引数":{"ratio":"最大心拍数に掛ける割合","name":"エラー文に出す項目名"},
#  "戻り値":{"ratio":"確かめた割合（そのまま返す）"},
#  "エラー":"数値でない、0 以下、1 を超える、または有限でない時は ValueError"}
def _check_ratio(ratio, name):
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # NaN と無限大を拒否する（NaN は自分自身と等しくない）
    if ratio != ratio or ratio in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if ratio <= 0 or ratio > 1:
        raise ValueError(name + "は 0 より大きく 1 以下にしてください")
    return ratio


# {"責務":{"_round_to_int":"数値を四捨五入（ROUND_HALF_UP）で整数にして返す"},
#  "処理":["repr の文字列から Decimal を作り、小数第一位で四捨五入する"],
#  "引数":{"value":"丸める数値（浮動小数）"},
#  "戻り値":{"value":"四捨五入した整数"},
#  "エラー":"なし（呼び出し側が有限の数を渡す）"}
def _round_to_int(value):
    # 浮動小数の誤差を避けるため、文字列経由で Decimal にしてから丸める
    return int(Decimal(repr(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# {"責務":{"heart_rate_zones":"年齢から最大心拍数を求め、下限と上限の割合で運動の目安の範囲を整数で返す"},
#  "処理":["年齢と割合を確かめる","最大心拍数を 220 から年齢を引いて求める","最大心拍数に下限と上限の割合を掛ける","各値を小数第一位で見て四捨五入し、整数にする"],
#  "引数":{"age":"年齢（歳、10 から 100 の整数）","low_ratio":"下限の割合（0 より大きく 1 以下）","high_ratio":"上限の割合（下限以上、1 以下）"},
#  "戻り値":{"最大心拍数":"220 から年齢を引いた整数（拍/分）","下限":"最大心拍数に下限の割合を掛けた整数（拍/分）","上限":"最大心拍数に上限の割合を掛けた整数（拍/分）"},
#  "エラー":"年齢が 10 から 100 の外、割合が不正、または下限が上限より大きい時は ValueError"}
def heart_rate_zones(age, low_ratio, high_ratio):
    _check_age(age)
    _check_ratio(low_ratio, "下限の割合")
    _check_ratio(high_ratio, "上限の割合")
    if low_ratio > high_ratio:
        raise ValueError("下限の割合は上限の割合以下にしてください")

    # 最大心拍数は 220 から年齢を引いた整数
    max_hr = 220 - age

    return {
        "最大心拍数": max_hr,
        "下限": _round_to_int(max_hr * low_ratio),
        "上限": _round_to_int(max_hr * high_ratio),
    }
