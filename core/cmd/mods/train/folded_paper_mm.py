# 紙を折った厚さを出す（U5521）。折る回数と紙の厚さ（ミリメートル）から、折り重ねた厚さを求める。
# 外部への通信・保存は行わない。
# 判断: 回数は整数（bool を除く）のみ受け付け、紙の厚さは数値として扱う。丸めは四捨五入（ROUND_HALF_UP）で小数第一位、計算は Decimal で行う。
# {"責務":{"module":"紙を折った回数と厚さから、折り重ねた後の厚さを小数第一位で求める"},
#  "処理":["_check_number: 数値で範囲内か確かめる","_check_int: 整数で範囲内か確かめる","folded_paper_mm: 紙の厚さ × 2 の回数乗を小数第一位に四捨五入する"],
#  "補足":"回数は 0〜30 回、紙の厚さは 0.01〜1.0 ミリメートルの範囲に限る。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が bool でない数で、下限以上上限以下にあるか確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","範囲内か確かめる（NaN は比較が偽になるため範囲外として拒否される）"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def _check_number(value, low, high, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not (low <= value <= high):
        raise ValueError(name + "は " + str(low) + " 以上 " + str(high) + " 以下にしてください")
    return value


# {"責務":{"_check_int":"値が bool でない整数で、下限以上上限以下にあるか確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","範囲内か確かめる"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, low, high, name):
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数で指定してください")
    if not (low <= value <= high):
        raise ValueError(name + "は " + str(low) + " 以上 " + str(high) + " 以下にしてください")
    return value


# {"責務":{"folded_paper_mm":"紙を折った回数と厚さから、折り重ねた後の厚さを小数第一位のミリメートルで求め、表示の形を付けて返す"},
#  "処理":["回数を 0〜30 の整数、厚さを 0.01〜1.0 の範囲で確かめる","紙の厚さ × 2 の回数乗を Decimal で求める","小数第一位に四捨五入する","値と単位と表示の文字列を辞書にする"],
#  "引数":{"folds":"折る回数（整数、0〜30）","thickness_mm":"紙の厚さ（ミリメートル、0.01〜1.0）"},
#  "戻り値":{"値":"折り重ねた厚さ（ミリメートル、小数第一位の数値）","単位":"ミリメートル","表示":"例 0.4 ミリメートル"},
#  "エラー":"回数または厚さが範囲外、または型が違う時は ValueError"}
def folded_paper_mm(folds, thickness_mm):
    _check_int(folds, 0, 30, "回数")
    _check_number(thickness_mm, 0.01, 1.0, "紙の厚さ")

    # 紙の厚さ × 2 の回数乗を Decimal で求める（2 の累乗は誤差なく表せる）
    raw = Decimal(repr(thickness_mm)) * (Decimal(2) ** folds)

    # 小数第一位に四捨五入する
    rounded = raw.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    return {"値": float(rounded), "単位": "ミリメートル", "表示": str(rounded) + " ミリメートル"}
