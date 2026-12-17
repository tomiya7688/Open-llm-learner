# 一小節の時間を出す（U5523）。速さ（拍毎分）と拍の数から、一小節の時間（秒）を求める。
# 外部への通信・保存は行わない。
# 判断: 拍の数は整数（bool を除く）のみ受け付け、速さは数値として扱う。丸めは四捨五入（ROUND_HALF_UP）で小数第二位、計算は Decimal で行う。
# {"責務":{"module":"速さと拍の数から、一小節の時間を小数第二位の秒で求める"},
#  "処理":["_check_number: 数値で範囲内か確かめる","_check_int: 整数で範囲内か確かめる","bar_seconds: 拍の数 × 60 ÷ 速さを小数第二位に四捨五入する"],
#  "補足":"速さは 30〜240、拍の数は 2〜12 の範囲に限る。"}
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


# {"責務":{"bar_seconds":"速さと拍の数から、一小節の時間を小数第二位の秒で求め、表示の形を付けて返す"},
#  "処理":["速さを 30〜240、拍の数を 2〜12 の整数として確かめる","拍の数 × 60 ÷ 速さを Decimal で求める","小数第二位に四捨五入する","値と単位と表示の文字列を辞書にする"],
#  "引数":{"bpm":"速さ（拍毎分、30〜240）","beats":"拍の数（整数、2〜12）"},
#  "戻り値":{"値":"一小節の時間（秒、小数第二位の数値）","単位":"秒","表示":"例 2.00 秒"},
#  "エラー":"速さまたは拍の数が範囲外、または型が違う時は ValueError"}
def bar_seconds(bpm, beats):
    _check_number(bpm, 30, 240, "速さ")
    _check_int(beats, 2, 12, "拍の数")

    # 拍の数 × 60 ÷ 速さを Decimal で求める
    raw = Decimal(beats) * Decimal("60") / Decimal(repr(bpm))

    # 小数第二位に四捨五入する
    rounded = raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {"値": float(rounded), "単位": "秒", "表示": str(rounded) + " 秒"}
