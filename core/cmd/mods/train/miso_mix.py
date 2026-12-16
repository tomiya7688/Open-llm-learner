# 味噌の大豆の重さと麹の割合から、麹と塩の量（グラム）を求める（U4704）。外部への通信・保存は行わない。
# {"責務":{"module":"大豆の重さに対する麹と塩の割合から、味噌の仕込みに必要な麹と塩の量を求める純粋関数を提供する"},
#  "処理":["大豆の重さを正の数として確かめる","麹と塩の割合が範囲内か確かめる","大豆の重さに各割合を掛け、小数第一位に四捨五入して二つに分けて返す"],
#  "補足":"判断（設計書に値が無いため仮に決めた）: 割合はいずれも大豆の重さに対するパーセント。麹は 0 より大きく 200 以下。塩は既定 40%（引数で変えられる）、0 より大きく 60 以下。丸めは ROUND_HALF_UP。"}
import math
from decimal import Decimal, ROUND_HALF_UP

# 麹の割合（パーセント）の上限と、塩の既定値と上限（仮の値）
KOJI_PCT_MAX = Decimal("200")
SALT_PCT_DEFAULT = Decimal("40")
SALT_PCT_MAX = Decimal("60")


# {"責務":{"_check_ratio":"割合が数値で、0 より大きく上限以下か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きく上限以下か確かめる"],
#  "引数":{"value":"確かめる割合（パーセント）","upper":"割合の上限（パーセント）","name":"エラー文に出す項目名"},
#  "戻り値":{"Decimal":"確かめた割合を Decimal にした値"},
#  "エラー":"数値でない、0 以下、上限を超える、または有限でない時は ValueError"}
def _check_ratio(value, upper, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    pct = Decimal(repr(value))
    if pct <= 0 or pct > upper:
        raise ValueError(name + "は 0 より大きく " + str(upper) + " 以下にしてください")
    return pct


# {"責務":{"miso_mix_amounts":"大豆の重さに麹と塩の割合を掛け、麹と塩の量を分けて返す"},
#  "処理":["大豆の重さを正の数として確かめる","麹の割合を 0 より大きく 200 以下で確かめる","塩の割合を 0 より大きく 60 以下で確かめる","大豆の重さに各割合を掛けて 100 で割り、小数第一位に四捨五入する"],
#  "引数":{"soybean_g":"大豆の重さ（グラム、正の数）","koji_pct":"麹の割合（大豆に対するパーセント、0 より大きく 200 以下）","salt_pct":"塩の割合（大豆に対するパーセント、既定 40、0 より大きく 60 以下）"},
#  "戻り値":{"麹":"麹の量（グラム、小数第一位の数値）","塩":"塩の量（グラム、小数第一位の数値）"},
#  "エラー":"大豆の重さが不正、または割合が範囲の外・数値でない時は ValueError"}
def miso_mix_amounts(soybean_g, koji_pct, salt_pct=40):
    # 大豆の重さは共通の正の数の確かめで見る
    if isinstance(soybean_g, bool) or not isinstance(soybean_g, (int, float)):
        raise ValueError("大豆の重さは数値で指定してください")
    if not math.isfinite(soybean_g) or soybean_g <= 0:
        raise ValueError("大豆の重さは 0 より大きい有限の数にしてください")

    koji = _check_ratio(koji_pct, KOJI_PCT_MAX, "麹の割合")
    salt = _check_ratio(salt_pct, SALT_PCT_MAX, "塩の割合")

    # 浮動小数の誤差を避けるため Decimal で計算する
    weight = Decimal(repr(soybean_g))
    koji_g = (weight * koji / Decimal("100")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    salt_g = (weight * salt / Decimal("100")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    # 麹と塩を別々の項目で返す
    return {"麹": float(koji_g), "塩": float(salt_g)}
