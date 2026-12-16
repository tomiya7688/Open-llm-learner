# コンクリートの必要な量を求める（U4525）。縦・横（m）と厚さ（cm）を引数で受け取り、立方メートルを返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"縦・横・厚さから必要なコンクリートの量（立方メートル）を求める"},
#  "処理":["_check_positive: 正の有限の数か確かめる","concrete_m3: 厚さを cm からメートルに直し、縦と横と掛けて小数第二位に丸める"],
#  "補足":"丸めは四捨五入。厚さはセンチメートルで受け取り、メートルに直してから計算する。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_positive":"値が 0 より大きい有限の実数（bool を除く）か確かめ、違えば拒否する"},
#  "処理":["bool と数値以外を拒否する","nan や無限大を拒否する","0 以下を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"float":"確かめた値を float にしたもの"},
#  "エラー":"数値でない、bool、nan、無限大、0 以下の時は ValueError"}
def _check_positive(value, name):
    # True や False は数値として扱わず、推測せずに拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きく指定してください")
    return float(value)


# {"責務":{"concrete_m3":"縦・横（m）と厚さ（cm）から、必要なコンクリートの量（立方メートル、小数第二位）を求める"},
#  "処理":["縦・横・厚さを正の数として確かめる","厚さを cm からメートルに直す","縦と横と厚さを掛ける","小数第二位に四捨五入する"],
#  "引数":{"length_m":"縦（m、0 より大きい数）","width_m":"横（m、0 より大きい数）","thickness_cm":"厚さ（cm、0 より大きい数）"},
#  "戻り値":{"float":"必要な量（立方メートル、小数第二位）"},
#  "エラー":"数値でない、有限でない、または 0 以下の値がある時は ValueError"}
def concrete_m3(length_m, width_m, thickness_cm):
    length = _check_positive(length_m, "縦")
    width = _check_positive(width_m, "横")
    thickness = _check_positive(thickness_cm, "厚さ")

    # 厚さは cm で受け取るので、百で割ってメートルに直す
    volume = length * width * (thickness / 100)

    # 浮動小数点の誤差を避けるため、文字列から十進数にして四捨五入する
    rounded = Decimal(repr(volume)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(rounded)
