# 紙の重さを求める（U4611）。坪量・縦・横・枚数を引数で受け取り、重さ（g、小数第一位）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"坪量と縦横と枚数から紙の重さを求める"},
#  "処理":["_positive_number: 正の数値か確かめる","_count: 正の整数か確かめる","paper_weight_g: 平方メートルに直し、坪量と枚数を掛けて小数第一位に丸める"],
#  "補足":"縦と横は cm で受け取り、一平方メートルは一万平方センチメートルとして換算する。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_positive_number":"値が正の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","0 以下なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または 0 以下の時は ValueError"}
def _positive_number(value, name):
    # bool は int の一種なので、数量として誤って通さないために先に除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きい値で指定してください")
    return value


# {"責務":{"_count":"枚数が正の整数（bool を除く）か確かめる"},
#  "処理":["bool を除く整数かどうか確かめる","1 以上か確かめる"],
#  "引数":{"count":"枚数"},
#  "戻り値":{"count":"確かめた枚数（そのまま返す）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def _count(count):
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("枚数は整数で指定してください")
    if count <= 0:
        raise ValueError("枚数は 1 以上で指定してください")
    return count


# {"責務":{"paper_weight_g":"坪量・縦・横・枚数から紙の重さ（g）を求める"},
#  "処理":["各値を検査する","縦と横を cm から平方メートルに直す（割る一万）","平方メートル当たりの重さに面積と枚数を掛ける","小数第一位に四捨五入する"],
#  "引数":{"gsm":"坪量（g/m²）","length_cm":"縦（cm）","width_cm":"横（cm）","count":"枚数（整数）"},
#  "戻り値":{"weight_g":"紙の重さ（g、小数第一位）"},
#  "エラー":"いずれかの値が不正（数値でない、0 以下、枚数が整数でない）時は ValueError"}
def paper_weight_g(gsm, length_cm, width_cm, count):
    gsm = _positive_number(gsm, "坪量")
    length_cm = _positive_number(length_cm, "縦")
    width_cm = _positive_number(width_cm, "横")
    count = _count(count)

    # 一平方メートルは 100 cm × 100 cm なので、cm² を一万で割って m² に直す
    area_m2 = Decimal(str(length_cm)) * Decimal(str(width_cm)) / Decimal(10000)
    weight = Decimal(str(gsm)) * area_m2 * Decimal(count)

    # 小数第一位に四捨五入して返す
    return float(weight.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
