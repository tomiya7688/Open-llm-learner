# 種の重さ・室温・次の仕込みの量から、種に足す粉と水の量（グラム）を出す（U5023）。純粋な計算だけを行い、外部への通信・保存・ファイル書き込みは行わない。
# 判断（設計書に値が無いため仮に決めた事項）:
#   - 室温は摂氏の有限な数（-20 以上 50 以下）、種の重さと仕込みの量は 0 より大きい数（グラム）とする。
#   - 室温で粉と水の割合（種の重さに対する倍率）を変える。25 度以上は 1.0 倍、18 度以上 25 度未満は 0.5 倍、18 度未満は 0.25 倍とする。
#   - 粉と水は同じ量とし、種の重さと割合の積を求める。ただし粉と水の合計が仕込みの量を超えないよう、仕込みの量の半分で上限を掛ける。
#   - 種の重さは仕込みの量以下でなければならない。
# {"責務":{"module":"種の重さ・室温・仕込みの量から、種に足す粉と水の量（グラム）を求める"},
#  "処理":["_check_number: 数値で、有限かつ範囲内か確かめる","_ratio_for_temperature: 室温から種に対する倍率を決める","sourdough_feed: 粉と水の量を求め、仕込みの量の半分を上限として小数第一位に丸める"],
#  "補足":"粉 = 水 = min（種の重さ × 倍率、仕込みの量 ÷ 2）。丸めは四捨五入（ROUND_HALF_UP）で行う。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が bool を除く数値で、有限かつ指定の範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","下限より大きい（または以上）か確かめる","上限以下か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"下限","maximum":"上限","include_min":"下限を含むかどうか"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, minimum, maximum, include_min):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    too_small = value < minimum if include_min else value <= minimum
    if too_small or value > maximum:
        raise ValueError(name + "の範囲が正しくありません")
    return value


# {"責務":{"_ratio_for_temperature":"室温から、種の重さに対する粉と水の倍率を決める"},
#  "処理":["25 度以上か確かめ、1.0 を返す","18 度以上 25 度未満か確かめ、0.5 を返す","それ以外は 0.25 を返す"],
#  "引数":{"room_temp_c":"室温（摂氏、確かめ済みの数）"},
#  "戻り値":"種の重さに掛ける倍率（小数）"}
def _ratio_for_temperature(room_temp_c):
    if room_temp_c >= 25:
        return 1.0
    if room_temp_c >= 18:
        return 0.5
    return 0.25


# {"責務":{"sourdough_feed":"種の重さ・室温・仕込みの量から、種に足す粉と水の量（グラム）を小数第一位で求める"},
#  "処理":["種の重さ・室温・仕込みの量を確かめる","種が仕込みの量以下か確かめる","室温から倍率を決める","種 × 倍率 と 仕込み ÷ 2 の小さい方を粉と水の量にする","小数第一位に四捨五入する"],
#  "引数":{"starter_g":"種の重さ（グラム、0 より大きく仕込みの量以下）","room_temp_c":"室温（摂氏、-20 以上 50 以下）","batch_g":"次の仕込みの量（グラム、0 より大きい数）"},
#  "戻り値":{"粉_g":"粉の量（グラム、小数第一位）","水_g":"水の量（グラム、小数第一位）"},
#  "エラー":"各引数が数値でない、有限でない、範囲外、または種が仕込みの量を超える時は ValueError"}
def sourdough_feed(starter_g, room_temp_c, batch_g):
    _check_number(starter_g, "種の重さ", 0, float("inf"), False)
    _check_number(room_temp_c, "室温", -20, 50, True)
    _check_number(batch_g, "仕込みの量", 0, float("inf"), False)
    if starter_g > batch_g:
        raise ValueError("種の重さは仕込みの量以下にしてください")

    # 室温で決まる倍率に種の重さを掛け、仕込みの量の半分を上限にする
    ratio = _ratio_for_temperature(room_temp_c)
    amount = min(Decimal(repr(starter_g)) * Decimal(repr(ratio)), Decimal(repr(batch_g)) / 2)

    # 表示用に小数第一位で四捨五入する
    flour = amount.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    # 粉と水は同じ量とする
    return {"粉_g": float(flour), "水_g": float(flour)}
