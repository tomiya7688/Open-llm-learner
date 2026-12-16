# 箱の周りの寸法と結び数から、必要な紙ひもの長さ（センチメートル）を出す（U5025）。純粋な計算だけを行い、外部への通信・保存・ファイル書き込みは行わない。
# 判断（設計書に値が無いため仮に決めた事項）:
#   - 結び一回の長さは既定値 10 センチメートルとし、引数で変えられるようにする。
#   - 箱の周りの寸法は 0 より大きい数、結び数は 0 以上の整数とする。
#   - 結果は小数第一位（センチメートル）に四捨五入して返す。
# {"責務":{"module":"箱の周りの寸法と結び数から、紙ひもの必要な長さ（センチメートル）を求める"},
#  "処理":["_check_number: 数値で、有限かつ条件を満たすか確かめる","_check_count: 結び数が 0 以上の整数か確かめる","paper_cord_length: 周りの寸法に結び一回の長さ × 結び数を足し、小数第一位に丸める"],
#  "補足":"長さ（cm）= 箱の周りの寸法 + 結び一回の長さ × 結び数。丸めは四捨五入（ROUND_HALF_UP）で行う。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"値が bool を除く数値で、有限かつ指定の下限・上限の範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","下限より大きい（または以上）か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"下限","include_min":"下限を含むかどうか"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または下限を外れる時は ValueError"}
def _check_number(value, name, minimum, include_min):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    too_small = value < minimum if include_min else value <= minimum
    if too_small:
        raise ValueError(name + "の範囲が正しくありません")
    return value


# {"責務":{"_check_count":"結び数が bool を除く 0 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","0 未満でないか確かめる"],
#  "引数":{"value":"確かめる結び数"},
#  "戻り値":{"value":"確かめた結び数（そのまま返す）"},
#  "エラー":"整数でない、または負の時は ValueError"}
def _check_count(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("結び数は整数で指定してください")
    if value < 0:
        raise ValueError("結び数は 0 以上にしてください")
    return value


# {"責務":{"paper_cord_length":"箱の周りの寸法と結び数から、紙ひもの必要な長さ（センチメートル）を小数第一位で求める"},
#  "処理":["周りの寸法・結び一回の長さ・結び数を確かめる","結び一回の長さ × 結び数 を周りの寸法に足す","小数第一位に四捨五入する"],
#  "引数":{"girth_cm":"箱の周りの寸法（センチメートル、0 より大きい数）","knot_count":"結びの数（0 以上の整数）","knot_length_cm":"結び一回の長さ（センチメートル、0 以上の数、既定値は 10）"},
#  "戻り値":"紙ひもの必要な長さ（センチメートル、小数第一位の数値）",
#  "エラー":"周りの寸法が 0 以下・数値でない、結び数が整数でない・負、または結び一回の長さが数値でない・負の時は ValueError"}
def paper_cord_length(girth_cm, knot_count, knot_length_cm=10):
    _check_number(girth_cm, "箱の周りの寸法", 0, False)
    _check_count(knot_count)
    _check_number(knot_length_cm, "結び一回の長さ", 0, True)

    # 周りの寸法に、結び一回の長さを結び数だけ足す
    raw = Decimal(repr(girth_cm)) + Decimal(repr(knot_length_cm)) * knot_count

    # 表示用に小数第一位で四捨五入する
    rounded = raw.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
