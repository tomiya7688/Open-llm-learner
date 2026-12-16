# 漬け床の材料の重さと塩の割合から塩の量（グラム）を求める（U4703）。外部への通信・保存は行わない。
# {"責務":{"module":"材料の重さと塩の割合から漬け床の塩の量を求める純粋関数を提供する"},
#  "処理":["材料の重さを正の数として確かめる","塩の割合が範囲内か確かめる","重さに割合を掛け、小数第一位に四捨五入する"],
#  "補足":"判断（設計書に値が無いため仮に決めた）: 塩の割合は材料の重さに対する「パーセント」（例: 5 は 5%）。許す範囲は 1 以上 20 以下（漬け物の一般的な塩分の範囲を含む余裕を持たせた値）。丸めは ROUND_HALF_UP。"}
import math
from decimal import Decimal, ROUND_HALF_UP

# 塩の割合（パーセント）の下限と上限（両端を含む、仮の値）
SALT_PCT_MIN = Decimal("1")
SALT_PCT_MAX = Decimal("20")


# {"責務":{"_check_positive":"値が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"pickle_salt_grams":"材料の重さと塩の割合から漬け床の塩の量をグラムで求める"},
#  "処理":["材料の重さを正の数として確かめる","塩の割合が 1 以上 20 以下か確かめる","重さに割合を掛けて 100 で割り、小数第一位に四捨五入する"],
#  "引数":{"material_g":"材料の重さ（グラム、正の数）","salt_pct":"塩の割合（パーセント、1 以上 20 以下）"},
#  "戻り値":{"grams":"塩の量（グラム、小数第一位の数値）"},
#  "エラー":"重さが 0 以下・数値でない・有限でない、または割合が範囲の外・数値でない時は ValueError"}
def pickle_salt_grams(material_g, salt_pct):
    _check_positive(material_g, "材料の重さ")

    # 割合は bool を除く数値だけを受け付ける
    if isinstance(salt_pct, bool) or not isinstance(salt_pct, (int, float)):
        raise ValueError("塩の割合は数値で指定してください")
    if not math.isfinite(salt_pct):
        raise ValueError("塩の割合は有限の数にしてください")
    pct = Decimal(repr(salt_pct))
    if pct < SALT_PCT_MIN or pct > SALT_PCT_MAX:
        raise ValueError("塩の割合は 1 以上 20 以下にしてください")

    # 重さに割合を掛け、パーセントの 100 で割る（浮動小数の誤差を避けるため Decimal を使う）
    grams = Decimal(repr(material_g)) * pct / Decimal("100")

    # 表示用に小数第一位へ四捨五入する
    rounded = grams.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
