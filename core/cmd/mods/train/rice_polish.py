# 精米の歩合（U4722）。玄米の重さと精米後の重さから歩合（％）を求め、小数第一位に丸めて返す。
# 外部への通信・保存は行わない。
# 判断（設計書に無い値）: 歩合は「精米後の重さ ÷ 玄米の重さ × 100」とする。重さの単位は問わないが、同じ単位で入力する。
# {"責務":{"module":"玄米と精米後の重さから精米の歩合を求める"},
#  "処理":["_positive_number: 玄米の重さが正の数か確かめる","_non_negative_number: 精米後の重さが 0 以上の数か確かめる","polish_ratio_percent: 精米後を玄米で割り、百分率にして丸める"],
#  "補足":"精米後の重さが玄米より重い時は、歩合が 100 を超えるので拒否する。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_positive_number":"値が正の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","0 以下なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または 0 以下の時は ValueError"}
def _positive_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きい値で指定してください")
    return value


# {"責務":{"_non_negative_number":"値が 0 以上の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","負の値なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または負の時は ValueError"}
def _non_negative_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value < 0:
        raise ValueError(f"{name}は 0 以上で指定してください")
    return value


# {"責務":{"polish_ratio_percent":"玄米と精米後の重さから精米の歩合（％）を求める"},
#  "処理":["玄米の重さ（正）と精米後の重さ（0 以上）を検査する","精米後が玄米より重ければ拒否する","精米後を玄米で割って百分率にする","小数第一位に四捨五入する"],
#  "引数":{"brown_kg":"玄米の重さ（0 より大きい）","polished_kg":"精米後の重さ（0 以上、玄米以下）"},
#  "戻り値":{"percent":"精米の歩合（％、小数第一位）"},
#  "エラー":"数値でない、0 以下、負、または精米後が玄米より重い時は ValueError"}
def polish_ratio_percent(brown_kg, polished_kg):
    brown_kg = _positive_number(brown_kg, "玄米の重さ")
    polished_kg = _non_negative_number(polished_kg, "精米後の重さ")
    if polished_kg > brown_kg:
        raise ValueError("精米後の重さは玄米の重さ以下で指定してください")

    # 浮動小数点の誤差を避けるため、文字列から Decimal にして計算する
    ratio = Decimal(str(polished_kg)) / Decimal(str(brown_kg)) * Decimal("100")

    # 小数第一位に四捨五入して返す
    return float(ratio.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
