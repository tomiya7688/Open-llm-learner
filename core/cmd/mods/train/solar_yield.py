# パネルの枚数・一枚の出力・日照時間・効率から、一日の発電量の目安（kWh、小数第二位）を求める（U4607）。
# 効率は呼び出し側が渡す。既定値は持たない。効率は 0 より大きく 1 以下の比率（例: 0.8）とする。
# 外部への通信・保存は行わない。
# {"責務":{"module":"太陽光パネルの一日の発電量の目安を、入力された値の積から求める"},
#  "処理":["_check_number: 数値であることと範囲を確かめる","solar_yield_kwh: 枚数・出力・時間・効率の積を kWh に直し、小数第二位に丸める"],
#  "補足":"丸めは四捨五入（ROUND_HALF_UP）で行う。Decimal を使い浮動小数の誤差を避ける。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が bool を除く数で、有限かつ指定の範囲にあるか確かめる"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","下限と比べる（0 を含むかは引数で決める）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","allow_zero":"0 を認めるか"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, allow_zero):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError(name + "が範囲外です")
    return value


# {"責務":{"solar_yield_kwh":"パネルの一日の発電量の目安（kWh）を、枚数・出力・日照時間・効率の積から小数第二位で求める"},
#  "処理":["枚数が 1 以上の整数か確かめる","出力・日照時間・効率を確かめる（効率は 0 より大きく 1 以下）","積を求めて 1000 で割り kWh に直す","小数第二位に四捨五入して返す"],
#  "引数":{"panel_count":"パネルの枚数（1 以上の整数）","output_w":"一枚の出力（W、0 より大きい数）","sun_hours":"一日の日照時間（時間、0 以上の数）","efficiency":"効率（0 より大きく 1 以下の比率、既定値なし）"},
#  "戻り値":{"kwh":"一日の発電量の目安（kWh、小数第二位の数値）"},
#  "エラー":"いずれかの引数が範囲外、または数値でない時は ValueError"}
def solar_yield_kwh(panel_count, output_w, sun_hours, efficiency):
    # 枚数は 1 以上の整数であることを確かめる（bool は整数として扱わない）
    if isinstance(panel_count, bool) or not isinstance(panel_count, int) or panel_count < 1:
        raise ValueError("パネルの枚数は 1 以上の整数にしてください")

    _check_number(output_w, "出力", allow_zero=False)
    _check_number(sun_hours, "日照時間", allow_zero=True)
    _check_number(efficiency, "効率", allow_zero=False)

    # 効率は比率なので 1 を超えることを拒否する
    if efficiency > 1:
        raise ValueError("効率は 0 より大きく 1 以下の比率にしてください")

    # 枚数 × 出力(W) × 時間 × 効率 を W時 にし、1000 で割って kWh に直す
    product = (
        Decimal(repr(panel_count))
        * Decimal(repr(output_w))
        * Decimal(repr(sun_hours))
        * Decimal(repr(efficiency))
    )
    kwh = product / Decimal(1000)

    # 表示用に小数第二位で四捨五入する
    return float(kwh.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
