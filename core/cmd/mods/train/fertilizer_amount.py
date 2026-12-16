# 植物の種類と面積から施す肥料の量（グラム）を求める（U4701）。外部への通信・保存は行わない。
# {"責務":{"module":"植物の種類と面積から肥料のグラム数を求める純粋関数を提供する"},
#  "処理":["植物の種類を表の値で確かめる","面積を正の数として確かめる","面積に一平方メートル当たりの量を掛け、整数グラムに四捨五入する"],
#  "補足":"判断（設計書に値が無いため仮に決めた）: 一平方メートル当たりの量は 野菜 10 g、果樹 15 g、花 8 g、芝 5 g。表に無い種類は拒否する。結果は整数グラム（四捨五入、ROUND_HALF_UP）。"}
import math
from decimal import Decimal, ROUND_HALF_UP

# 植物の種類ごとの一平方メートル当たりの肥料量（グラム、仮の値）
RATE_G_PER_M2 = {
    "野菜": Decimal("10"),
    "果樹": Decimal("15"),
    "花": Decimal("8"),
    "芝": Decimal("5"),
}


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


# {"責務":{"fertilizer_amount_grams":"植物の種類と面積から施す肥料の量を整数グラムで求める"},
#  "処理":["植物の種類が表にあるか確かめる","面積を正の数として確かめる","面積と一平方メートル当たりの量の積を、整数グラムに四捨五入する"],
#  "引数":{"plant":"植物の種類（野菜・果樹・花・芝のいずれか）","area_m2":"面積（平方メートル、正の数）"},
#  "戻り値":{"grams":"施す肥料の量（整数グラム）"},
#  "エラー":"種類が表に無い、または面積が 0 以下・数値でない・有限でない時は ValueError"}
def fertilizer_amount_grams(plant, area_m2):
    if not isinstance(plant, str) or plant not in RATE_G_PER_M2:
        raise ValueError("植物の種類は " + "・".join(RATE_G_PER_M2) + " のいずれかにしてください")
    _check_positive(area_m2, "面積")

    # 浮動小数の誤差を避けるため Decimal で掛ける
    raw = Decimal(repr(area_m2)) * RATE_G_PER_M2[plant]

    # 表示用に整数グラムへ四捨五入する
    grams = raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(grams)
