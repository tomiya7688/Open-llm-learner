# 木材の体積（U4723）。縦・横・長さ（いずれもメートル）から体積（立方メートル）を求め、小数第三位に丸めて返す。
# 外部への通信・保存は行わない。
# 判断（設計書に無い値）: 寸法の単位はメートルとし、丸めは小数第三位（0.001 m³、四捨五入）とする。
# {"責務":{"module":"木材の寸法から体積（立方メートル）を求める"},
#  "処理":["_positive_number: 寸法が正の数か確かめる","timber_volume_m3: 三つの寸法を掛け、小数第三位に丸める"],
#  "補足":"寸法に 0 や負の値を認めないのは、体積が意味を持たないため。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_positive_number":"寸法が正の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","0 以下なら拒否する"],
#  "引数":{"value":"確かめる寸法","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または 0 以下の時は ValueError"}
def _positive_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きい値で指定してください")
    return value


# {"責務":{"timber_volume_m3":"縦・横・長さから木材の体積（m³）を求める"},
#  "処理":["三つの寸法を正の数として検査する","三つを掛け合わせる","小数第三位に四捨五入する"],
#  "引数":{"width_m":"縦（m、0 より大きい）","height_m":"横（m、0 より大きい）","length_m":"長さ（m、0 より大きい）"},
#  "戻り値":{"volume_m3":"木材の体積（m³、小数第三位）"},
#  "エラー":"いずれかの寸法が数値でない、または 0 以下の時は ValueError"}
def timber_volume_m3(width_m, height_m, length_m):
    width_m = _positive_number(width_m, "縦")
    height_m = _positive_number(height_m, "横")
    length_m = _positive_number(length_m, "長さ")

    # 浮動小数点の誤差を避けるため、文字列から Decimal にして掛ける
    volume = Decimal(str(width_m)) * Decimal(str(height_m)) * Decimal(str(length_m))

    # 小数第三位に四捨五入して返す
    return float(volume.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
