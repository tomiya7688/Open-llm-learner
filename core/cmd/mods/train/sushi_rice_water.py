# 寿司飯の水の量（ミリリットル）を米の重さと米の種類から求める（U5202）。
# 設計書の式「米の重さに種類ごとの水の割合（新米 1.1、普通 1.2、古米 1.3）を掛け、整数のミリリットルに丸める」に従う。
# 判断（設計書に無い値の仮決め）:
#   - 米の重さは 1 グラム以上 5000 グラム以下とする（0 は料理として扱わない）。
#   - 小数の計算は誤差を避けるため Decimal で行い、0.5 は切り上げる（四捨五入）。
# 外部への通信・ファイルの書き込み・保存は行わない。
# {"責務":{"module":"寿司飯の水の量を、米の重さと種類の割合から求める"},
#  "処理":["_require_number: 値が bool を除く有限の数で、範囲内か確かめる","sushi_rice_water: 種類を表で引き、重さに割合を掛けて整数に丸める"],
#  "補足":"未知の米の種類や範囲外の重さは ValueError で拒否する。結果は整数のミリリットル。"}

import math
from decimal import Decimal, ROUND_HALF_UP

# 米の種類ごとの水の割合（米の重さに掛ける）
WATER_RATIO = {
    "新米": Decimal("1.1"),
    "普通": Decimal("1.2"),
    "古米": Decimal("1.3"),
}
# 米の重さの有効範囲（グラム）
RICE_MIN_G = 1.0
RICE_MAX_G = 5000.0


# {"責務":{"_require_number":"値が bool を除く有限の数で、指定の範囲内であるか確かめる"},
#  "処理":["bool を除く数か確かめる","有限かどうか確かめる","範囲内か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"下限（含む）","high":"上限（含む）"},
#  "戻り値":{"value":"数として確かめた値（float）"},
#  "エラー":"数でない、有限でない、範囲外の時は ValueError"}
def _require_number(value, name, low, high):
    # bool は数として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or value > high:
        raise ValueError(name + "が範囲外です")
    return float(value)


# {"責務":{"sushi_rice_water":"米の重さと種類から寿司飯の水の量（ミリリットル）を求めて返す"},
#  "処理":["米の重さを範囲で確かめる","種類が表にあるか確かめる","重さに割合を掛けて整数のミリリットルに四捨五入する"],
#  "引数":{"rice_g":"米の重さ（グラム、1 以上 5000 以下）","rice_kind":"米の種類（新米・普通・古米のいずれか）"},
#  "戻り値":{"ml":"水の量（ミリリットル、整数）"},
#  "エラー":"米の重さが数でない、範囲外の時、または種類が表に無い時は ValueError"}
def sushi_rice_water(rice_g, rice_kind):
    # 米の重さを確かめる
    grams = _require_number(rice_g, "米の重さ", RICE_MIN_G, RICE_MAX_G)

    # 種類が表にあるか確かめる（推測せず拒否する）
    if not isinstance(rice_kind, str) or rice_kind not in WATER_RATIO:
        raise ValueError("米の種類が表にありません")

    # Decimal で掛けて、0.5 は切り上げて整数にする
    product = Decimal(str(grams)) * WATER_RATIO[rice_kind]
    return int(product.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
