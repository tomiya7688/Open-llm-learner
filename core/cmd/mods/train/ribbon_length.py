# 箱の縦・横・巻き数・結び目の数から必要なリボンの長さ（センチメートル）を求める（U5012）。
# 外部への通信・保存は行わない。
# {"責務":{"module":"箱に掛けるリボンの必要な長さを求める"},
#  "処理":["_check_positive: 数値が 0 より大きい有限の数か確かめる","_check_count: 結び目の数が 0 以上の整数か確かめる","ribbon_length: 箱の周りに巻き数を掛け、結び目一つ分を足す"],
#  "補足":"判断（設計書に無い値を仮に決めた）: 設計書の『高さ』は箱の高さではなく、周りに掛ける巻き数として扱う（式の単位をセンチメートルに揃えるため）。結び目一つ分は 10 センチメートルとする。周りは縦と横の和の二倍とする。小数第一位に四捨五入する。"}
from decimal import Decimal, ROUND_HALF_UP

# 結び目一つ分の長さ（センチメートル、仮）
KNOT_LENGTH_CM = 10.0


# {"責務":{"_check_positive":"値が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"_check_count":"結び目の数が 0 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","0 以上か確かめる"],
#  "引数":{"value":"確かめる値"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、または負の時は ValueError"}
def _check_count(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("結び目の数は整数で指定してください")
    if value < 0:
        raise ValueError("結び目の数は 0 以上にしてください")
    return value


# {"責務":{"ribbon_length":"箱の周りに巻き数を掛け、結び目一つ分を足した必要なリボンの長さを返す"},
#  "処理":["縦と横と巻き数を正の数として確かめる","結び目の数を 0 以上の整数として確かめる","周り（縦と横の和の二倍）に巻き数を掛け、結び目の長さを足す","小数第一位に四捨五入する"],
#  "引数":{"width_cm":"箱の縦（センチメートル、正の数）","depth_cm":"箱の横（センチメートル、正の数）","wrap_count":"周りに掛ける巻き数（正の数、設計書の『高さ』に当たる）","knot_count":"結び目の数（0 以上の整数）"},
#  "戻り値":{"長さ(cm)":"必要なリボンの長さ（センチメートル、小数第一位の数値）"},
#  "エラー":"数値の検査に失敗、または結び目の数が 0 未満・整数でない時は ValueError"}
def ribbon_length(width_cm, depth_cm, wrap_count, knot_count):
    _check_positive(width_cm, "箱の縦")
    _check_positive(depth_cm, "箱の横")
    _check_positive(wrap_count, "巻き数")
    _check_count(knot_count)

    # 箱の周り（縦と横の和の二倍）に巻き数を掛ける
    girth = 2 * (width_cm + depth_cm)
    raw = girth * wrap_count + knot_count * KNOT_LENGTH_CM

    # 表示用に小数第一位で四捨五入する（浮動小数の誤差を避けるため Decimal を使う）
    rounded = Decimal(repr(raw)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return {"長さ(cm)": float(rounded)}
