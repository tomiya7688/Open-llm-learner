# 縦・横・厚さから、コンクリートの必要量（立方メートル）を出す（U5503）。引数の寸法（メートル）から必要な量を返す。
# 外部への通信・保存は行わない。
# 判断: 切り上げは小数第二位の ROUND_CEILING（正の値は常に上へ丸める）とし、戻り値は小数第二位までの float にする。
# {"責務":{"module":"縦・横・厚さから、コンクリートの必要量を求める"},
#  "処理":["_check_number: 数値・有限・範囲を確かめる","slab_concrete_m3: 縦 × 横 × 厚さ × 1.05 を Decimal で求める","小数第二位に切り上げる"],
#  "補足":"1.05 はこぼれの余裕。浮動小数の誤差で切り上げが動かないよう、値を文字列にしてから Decimal で計算する。"}
from decimal import Decimal, ROUND_CEILING


# {"責務":{"_check_number":"値が数値で有限かつ範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","low 以上 high 以下か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"許す最小値（含む）","high":"許す最大値（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan と無限大は計算できないので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or value > high:
        raise ValueError(name + "は" + str(low) + "以上" + str(high) + "以下にしてください")
    return value


# {"責務":{"slab_concrete_m3":"縦・横・厚さから、こぼれの余裕を含めたコンクリートの必要量（立方メートル）を求める"},
#  "処理":["3 つの寸法を範囲内か確かめる","縦 × 横 × 厚さ × 1.05 を Decimal で求める","小数第二位に切り上げ、float にして返す"],
#  "引数":{"length_m":"縦（メートル、0.1〜20）","width_m":"横（メートル、0.1〜20）","thickness_m":"厚さ（メートル、0.1〜20）"},
#  "戻り値":{"cubic_m":"必要な量（立方メートル、小数第二位までの float）"},
#  "副作用":"なし",
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def slab_concrete_m3(length_m, width_m, thickness_m):
    _check_number(length_m, "縦", 0.1, 20)
    _check_number(width_m, "横", 0.1, 20)
    _check_number(thickness_m, "厚さ", 0.1, 20)

    # こぼれの余裕 1.05 を掛けて、必要な体積にする
    value = (
        Decimal(str(length_m))
        * Decimal(str(width_m))
        * Decimal(str(thickness_m))
        * Decimal("1.05")
    )

    # 小数第二位に切り上げる（足りないよりは多めに頼むため）
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_CEILING)
    return float(rounded)
