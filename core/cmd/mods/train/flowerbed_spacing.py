# 花壇の株の間隔を求める（U4523）。花壇の長さと株の数を引数で受け取り、間隔（cm、小数第一位）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"花壇の長さと株の数から株の間隔を求める"},
#  "処理":["_check_number: 数値として有効か確かめる","plant_spacing_cm: 長さを株の数から一つ引いた数で割り、小数第一位に丸める"],
#  "補足":"株は花壇の両端に植える前提で、株と株の間は（株の数 − 1）か所になる。丸めは四捨五入。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が有限の実数（bool を除く）か確かめ、違えば拒否する"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"float":"確かめた値を float にしたもの"},
#  "エラー":"数値でない、bool、nan、無限大の時は ValueError"}
def _check_number(value, name):
    # True や False は数値として扱わず、推測せずに拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数で指定してください")
    return float(value)


# {"責務":{"plant_spacing_cm":"花壇の長さと株の数から、株の間隔（cm、小数第一位）を求める"},
#  "処理":["花壇の長さを数値として確かめる","株の数が整数で 2 以上か確かめる","長さを株の数から一つ引いた数で割る","小数第一位に四捨五入する"],
#  "引数":{"length_cm":"花壇の長さ（cm、0 より大きい数）","count":"株の数（整数、2 以上）"},
#  "戻り値":{"float":"株の間隔（cm、小数第一位）"},
#  "エラー":"長さが数値でない、0 以下、株の数が整数でない、または 2 未満の時は ValueError"}
def plant_spacing_cm(length_cm, count):
    length = _check_number(length_cm, "花壇の長さ")
    if length <= 0:
        raise ValueError("花壇の長さは 0 より大きく指定してください")
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("株の数は整数で指定してください")
    if count < 2:
        raise ValueError("株の数は 2 以上で指定してください")

    # 株と株の間は（株の数 − 1）か所になる
    spacing = length / (count - 1)

    # 浮動小数点の誤差を避けるため、文字列から十進数にして四捨五入する
    rounded = Decimal(repr(spacing)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
