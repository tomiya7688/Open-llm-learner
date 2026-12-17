# 床に貼るタイルの枚数を出す（U5522）。床の縦横（メートル）とタイルの縦横（センチメートル）から、必要な枚数を求める。
# 外部への通信・保存は行わない。
# 判断: 床とタイルの縦横は各辺ごとに範囲を確かめる（設計書の範囲を辺ごとに適用）。端数は切り上げ（ROUND_CEILING）、計算は Decimal で行う。
# {"責務":{"module":"床の面積と一枚のタイルの面積から、1.1 倍の面積を覆う枚数を切り上げで求める"},
#  "処理":["_check_number: 入力が数値で範囲内か確かめる","floor_tile_count: 床の面積 × 1.1 ÷ タイル一枚の面積を切り上げる"],
#  "補足":"床の各辺は 0.5〜30 メートル、タイルの各辺は 5〜120 センチメートルに限る。"}
from decimal import Decimal, ROUND_CEILING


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


# {"責務":{"floor_tile_count":"床の縦横とタイルの縦横から、床の面積の 1.1 倍を覆う枚数を切り上げで求め、表示の形を付けて返す"},
#  "処理":["床の各辺を 0.5〜30 m、タイルの各辺を 5〜120 cm の範囲で確かめる","床の面積 × 1.1 を求める","タイル一枚の面積（cm を m に直した値の積）で割る","切り上げて整数の枚数にする"],
#  "引数":{"floor_w_m":"床の横（メートル、0.5〜30）","floor_h_m":"床の縦（メートル、0.5〜30）","tile_w_cm":"タイルの横（センチメートル、5〜120）","tile_h_cm":"タイルの縦（センチメートル、5〜120）"},
#  "戻り値":{"値":"必要な枚数（整数）","単位":"枚","表示":"例 147 枚"},
#  "エラー":"床またはタイルの辺が範囲外、または数値でない時は ValueError"}
def floor_tile_count(floor_w_m, floor_h_m, tile_w_cm, tile_h_cm):
    _check_number(floor_w_m, 0.5, 30, "床の横")
    _check_number(floor_h_m, 0.5, 30, "床の縦")
    _check_number(tile_w_cm, 5, 120, "タイルの横")
    _check_number(tile_h_cm, 5, 120, "タイルの縦")

    # 床の面積の 1.1 倍（余分を見込む）を Decimal で求める
    floor_area = Decimal(repr(floor_w_m)) * Decimal(repr(floor_h_m))
    need_area = floor_area * Decimal("1.1")

    # タイル一枚の面積をメートルで求める（cm を 100 で割ってから掛ける）
    tile_area = (Decimal(repr(tile_w_cm)) / Decimal("100")) * (Decimal(repr(tile_h_cm)) / Decimal("100"))

    # 必要な面積を一枚の面積で割り、端数は切り上げる
    count = int((need_area / tile_area).to_integral_value(rounding=ROUND_CEILING))

    return {"値": count, "単位": "枚", "表示": str(count) + " 枚"}
