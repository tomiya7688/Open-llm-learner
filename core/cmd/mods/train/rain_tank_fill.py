# 屋根の面積と雨量と集水効率から雨水タンクの貯まる量を出す（U5211）。外部への通信・保存は行わない。
# 判断の記録（設計書に無い値を仮に決めた）:
#   - 面積は 0 より大きい数、雨量は 0 以上の数、効率は 0 より大きく 1 以下の数とする。
#   - 量は小数第一位で四捨五入して整数リットルにする（ROUND_HALF_UP）。
# {"責務":{"module":"屋根の面積と雨量と集水効率から雨水タンクに貯まる水の量を求める"},
#  "処理":["_check_number: 数値か、範囲内かを確かめる","rain_tank_fill: 面積・雨量・効率を掛け、整数リットルに丸める"],
#  "補足":"一平方メートル一ミリメートルを一リットルとする。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が数値で、下限より大きい（または以上の）範囲にあるか確かめる"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","範囲を外れていないか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"下限の値","inclusive":"下限を含むかどうか"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def _check_number(value, name, low, inclusive):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or (value == low and not inclusive):
        raise ValueError(name + "の値が範囲外です")
    return value


# {"責務":{"rain_tank_fill":"屋根の面積と雨量と集水効率から貯まる水の量を整数リットルで求める"},
#  "処理":["面積・雨量・効率を範囲内か確かめる","面積・雨量・効率を掛ける","小数第一位で四捨五入して整数にする"],
#  "引数":{"area_m2":"屋根の面積（平方メートル、0 より大きい）","rain_mm":"雨量（ミリメートル、0 以上）","efficiency":"集水の効率（0 より大きく 1 以下）"},
#  "戻り値":{"量":"貯まる水の量（整数リットル）","単位":"リットル"},
#  "エラー":"面積・雨量・効率が範囲外、または数値でない時は ValueError"}
def rain_tank_fill(area_m2, rain_mm, efficiency):
    _check_number(area_m2, "面積", 0, False)
    _check_number(rain_mm, "雨量", 0, True)
    _check_number(efficiency, "集水の効率", 0, False)
    if efficiency > 1:
        raise ValueError("集水の効率は 1 以下にしてください")

    # 浮動小数の誤差を避けるため、文字列経由の Decimal で計算する
    raw = Decimal(repr(area_m2)) * Decimal(repr(rain_mm)) * Decimal(repr(efficiency))

    # 整数リットルに四捨五入する
    liters = int(raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    return {"量": liters, "単位": "リットル"}
