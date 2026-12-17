# 写真の印刷費を求める（U5407）。枚数と一枚の値段から、合計の額（円）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 結果は {"値": 円の整数, "表示": "1234 円"} の辞書で返す（表示の形を試験で確かめるため）。
# 判断: 枚数と単価は整数だけを受け付け、小数や真偽値は拒否する（円の端数を作らないため）。
# {"責務":{"module":"枚数と一枚の値段から写真の印刷費（円）を求める"},
#  "処理":["_require_int: 整数の型と範囲を確かめる","photo_print_cost_yen: 枚数 × 単価を求め、50 枚以上なら 10 パーセント引き、円の整数に四捨五入する"],
#  "補足":"割引の 10 パーセントは Decimal で求め、端数は四捨五入（ROUND_HALF_UP）にする。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_require_int":"整数の型と範囲を確かめる"},
#  "処理":["真偽値や整数以外の型なら拒否する","範囲の外なら拒否する"],
#  "引数":{"name":"項目名（エラー文に使う）","value":"確かめる値","low":"下限（含む）","high":"上限（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _require_int(name, value, low, high):
    # True / False は int の一種だが、枚数や単価としては拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if not low <= value <= high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"photo_print_cost_yen":"枚数と一枚の値段から、写真の印刷費の合計（円）を求める"},
#  "処理":["枚数は 1〜1000、単価は 10〜500 円か確かめる","合計 = 枚数 × 単価を求める","50 枚以上なら合計の 10 パーセントを引く","円の整数に四捨五入して表示の文字列を作る"],
#  "引数":{"count":"枚数、1〜1000","unit_yen":"一枚の値段（円）、10〜500"},
#  "戻り値":{"値":"合計の額（円）の整数","表示":"合計と単位の文字列（例: 1234 円）"},
#  "エラー":"範囲の外、または整数でない時は ValueError"}
def photo_print_cost_yen(count, unit_yen):
    count = _require_int("枚数", count, 1, 1000)
    unit_yen = _require_int("単価", unit_yen, 10, 500)

    subtotal = Decimal(count * unit_yen)
    # 50 枚以上は合計の 10 パーセントを引く（50 枚ちょうどを含む）
    discount = subtotal * Decimal("0.10") if count >= 50 else Decimal("0")
    total = (subtotal - discount).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    return {"値": int(total), "表示": f"{int(total)} 円"}
