# 編み目から長さを出す（U4510）。目数・段数と編み目の幅と高さ（cm）を引数で受け取り、必要な長さを返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"目数・段数と編み目の寸法から編み地の長さ（cm）を求める"},
#  "処理":["_to_fraction: 数値を検査して誤差のない分数にする","_count_value: 目数・段数を正の整数として検査する","knit_length_cm: 目数に幅を掛けて長さを、段数に高さを掛けて高さを求める"],
#  "補足":"目数と段数は数えた数なので整数だけを受け付ける。編み目の寸法は実測の値を呼び出し側が渡す。"}
import math
from fractions import Fraction


# {"責務":{"_to_fraction":"数値を検査し、誤差のない分数にする"},
#  "処理":["bool と数値以外を拒否する","無限大と NaN を拒否する","文字列経由で分数にする"],
#  "引数":{"value":"検査する数値","name":"エラー文に出す項目名"},
#  "戻り値":{"分数":"検査済みの値を表す Fraction"},
#  "エラー":"数値でない、bool、無限大、NaN の時は ValueError"}
def _to_fraction(value, name):
    # bool は数量として意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    return Fraction(str(value))


# {"責務":{"_count_value":"目数や段数を、1 以上の整数として検査する"},
#  "処理":["bool と整数以外を拒否する","1 より小さい値を拒否する"],
#  "引数":{"value":"検査する数","name":"エラー文に出す項目名"},
#  "戻り値":{"整数":"検査済みの整数"},
#  "エラー":"整数でない、bool、または 1 より小さい時は ValueError"}
def _count_value(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 1:
        raise ValueError(f"{name} は 1 以上で指定してください")
    return value


# {"責務":{"knit_length_cm":"目数・段数と編み目の寸法から編み地の長さ（cm）を求める"},
#  "処理":["目数と段数を整数として検査する","編み目の幅と高さを正の数として検査する","目数に幅を掛けて長さを求める","段数に高さを掛けて高さを求める","float に変換して辞書で返す"],
#  "引数":{"stitches":"目数（1 以上の整数）","rows":"段数（1 以上の整数）","stitch_width_cm":"編み目の幅（cm、0 より大きい数値）","row_height_cm":"編み目の高さ（cm、0 より大きい数値）"},
#  "戻り値":{"長さ":"目数に幅を掛けた長さ（cm）","高さ":"段数に高さを掛けた高さ（cm）"},
#  "エラー":"目数や段数が整数でない、1 未満の時、または寸法が数値でない、0 以下の時は ValueError"}
def knit_length_cm(stitches, rows, stitch_width_cm, row_height_cm):
    stitch_count = _count_value(stitches, "目数")
    row_count = _count_value(rows, "段数")
    width = _to_fraction(stitch_width_cm, "編み目の幅")
    height = _to_fraction(row_height_cm, "編み目の高さ")
    if width <= 0 or height <= 0:
        raise ValueError("編み目の寸法は 0 より大きい値で指定してください")

    # 目数に幅を掛けたものを長さとする
    length = stitch_count * width

    # 段数に高さを掛けたものを高さとする
    total_height = row_count * height

    return {"長さ": float(length), "高さ": float(total_height)}
