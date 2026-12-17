# 写真の縮小の率を求める（U5516）。元の幅と目標の幅（ピクセル）から縮小の率（パーセント）を返す。
# 外部への通信・ファイルI/O は行わない。
# 判断: 目標の幅は 1 ピクセル以上、元以下とする（設計書に下限が無いため 1 を置いた）。
# {"責務":{"module":"元の幅と目標の幅から縮小の率（パーセント）を求める"},
#  "処理":["_check_pixels: 整数で範囲内のピクセル数か確かめる","photo_scale_percent: 目標 ÷ 元 × 100 を小数第一位に四捨五入する"],
#  "補足":"四捨五入は小数第一位で、0.05 は切り上げる（ROUND_HALF_UP）。"}
from decimal import Decimal, ROUND_HALF_UP

# 判断: 元の幅の上限は設計書どおり 20000 ピクセルとする
_ORIGINAL_MAX = 20000


# {"責務":{"_check_pixels":"ピクセル数が整数で、指定の範囲内かを確かめる"},
#  "処理":["bool を除く整数か確かめる","範囲外なら拒否する"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー表示に使う項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、bool、または範囲外の時は ValueError"}
def _check_pixels(value, low, high, name):
    # bool は int の一種だが、ピクセル数としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数のピクセル数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name}は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"photo_scale_percent":"元の幅と目標の幅から縮小の率（パーセント）を求める"},
#  "処理":["元の幅を 1〜20000 ピクセルの整数として確かめる","目標の幅を 1 以上、元以下の整数として確かめる","目標 ÷ 元 × 100 を小数第一位に四捨五入する"],
#  "引数":{"original_px":"元の幅（ピクセル、1〜20000 の整数）","target_px":"目標の幅（ピクセル、1 以上で元以下の整数）"},
#  "戻り値":{"percent":"縮小の率（パーセント、小数第一位までの float。例: 50.0）"},
#  "エラー":"整数でない、範囲外、または目標が元より大きい時は ValueError"}
def photo_scale_percent(original_px, target_px):
    # 元の幅を範囲内で確かめる
    original = _check_pixels(original_px, 1, _ORIGINAL_MAX, "元の幅")
    # 目標の幅は元以下で確かめる
    target = _check_pixels(target_px, 1, original, "目標の幅")
    # Decimal で割り算し、浮動小数点の誤差で四捨五入が変わらないようにする
    ratio = Decimal(target) * 100 / Decimal(original)
    # 小数第一位に四捨五入して float にする
    return float(ratio.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
