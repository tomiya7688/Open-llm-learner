# 草餅の餅米の量（グラム）を草の重さと比から求める（U5203）。
# 設計書の式「草の重さに比を掛け、切り捨てで整数グラムにする」に従う。比の既定値は 1.5。
# 判断（設計書に無い値の仮決め）:
#   - 草の重さは 1 グラム以上 5000 グラム以下とする。
#   - 比は 0 より大きく 10 以下とする（既定 1.5）。
#   - 小数の計算は誤差を避けるため Decimal で行う。
# 外部への通信・ファイルの書き込み・保存は行わない。
# {"責務":{"module":"草餅の餅米の量を、草の重さと比から切り捨てで求める"},
#  "処理":["_require_number: 値が bool を除く有限の数で、範囲内か確かめる","kusamochi_rice: 草の重さに比を掛け、切り捨てで整数にする"],
#  "補足":"範囲外や数でない入力は ValueError で拒否する。結果は整数のグラム。"}

import math
from decimal import Decimal, ROUND_FLOOR

# 草の重さの有効範囲（グラム）
GRASS_MIN_G = 1.0
GRASS_MAX_G = 5000.0
# 比の既定値と有効範囲
DEFAULT_RATIO = 1.5
RATIO_MIN = 0.0
RATIO_MAX = 10.0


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


# {"責務":{"kusamochi_rice":"草の重さと比から餅米の量（グラム）を切り捨てで求めて返す"},
#  "処理":["草の重さと比を範囲で確かめる","草の重さに比を Decimal で掛ける","切り捨てで整数グラムにして返す"],
#  "引数":{"grass_g":"草の重さ（グラム、1 以上 5000 以下）","ratio":"餅米と草の比（0 より大きく 10 以下、既定 1.5）"},
#  "戻り値":{"rice_g":"餅米の量（グラム、整数）"},
#  "エラー":"草の重さか比が数でない、有限でない、範囲外の時は ValueError"}
def kusamochi_rice(grass_g, ratio=DEFAULT_RATIO):
    # 草の重さを確かめる
    grass = _require_number(grass_g, "草の重さ", GRASS_MIN_G, GRASS_MAX_G)

    # 比は 0 を含まない範囲で確かめる（0 の比は餅米が 0 になるため拒否する）
    rate = _require_number(ratio, "比", RATIO_MIN, RATIO_MAX)
    if rate <= RATIO_MIN:
        raise ValueError("比は 0 より大きい数にしてください")

    # 切り捨てで整数グラムにする
    product = Decimal(str(grass)) * Decimal(str(rate))
    return int(product.to_integral_value(rounding=ROUND_FLOOR))
