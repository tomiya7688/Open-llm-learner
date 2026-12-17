# 植え付けの株数を求める（U5412）。畑の面積（平方メートル）と株の間隔（センチメートル）を受け取り、株数（株）を返す。
# 判断: 株数は切り捨てる（間隔の円の中に収まる株だけを数えるため）。株数の表示は「N 株」とする。
# 外部への通信・ファイルI/Oは行わない。
# {"責務":{"module":"畑の面積と株の間隔から株数を切り捨てで求め、表示文を作る"},
#  "処理":["_to_frac: 数値を検査して Fraction にする","_check_range: 範囲外や不正な値を拒否する","planting_plant_count: 面積 × 10000 ÷ (間隔 × 間隔) を切り捨てる","planting_plant_count_display: 株数に単位を付けた表示文を作る"],
#  "補足":"1 平方メートルは 10000 平方センチメートルなので、面積を平方センチメートルに直してから間隔の二乗で割る。"}
import math
from fractions import Fraction

# 面積の範囲（平方メートル）と株の間隔の範囲（センチメートル）
_AREA_MIN = Fraction(1, 10)
_AREA_MAX = Fraction(1000)
_SPACING_MIN = Fraction(5)
_SPACING_MAX = Fraction(200)
# 1 平方メートルは 10000 平方センチメートル
_CM2_PER_M2 = 10000


# {"責務":{"_to_frac":"数値を検査し、正確な分数に変換する"},
#  "処理":["真偽値・文字列・有限でない値を拒否する","str を経由して分数にし、浮動小数の誤差を避ける"],
#  "引数":{"value":"変換する数値","name":"エラー文に使う項目名"},
#  "戻り値":{"Fraction":"変換した分数"},
#  "エラー":"数値でない、有限でない時は ValueError"}
def _to_frac(value, name):
    # 真偽値は数値に見えるが、入力の取り違えなので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return Fraction(str(value))


# {"責務":{"_check_range":"値が指定の範囲に入っているか検査する"},
#  "処理":["範囲の下限と上限を比べる","範囲外なら項目名と範囲を示して拒否する"],
#  "引数":{"value":"検査する分数","low":"下限","high":"上限","name":"項目名"},
#  "戻り値":{},
#  "エラー":"範囲外の時は ValueError"}
def _check_range(value, low, high, name):
    if value < low or value > high:
        raise ValueError(f"{name} は {float(low)} 以上 {float(high)} 以下で指定してください")


# {"責務":{"planting_plant_count":"畑の面積と株の間隔から株数を切り捨てで求める"},
#  "処理":["面積と間隔を検査して分数にする","面積を平方センチメートルに直す","面積 × 10000 ÷ (間隔 × 間隔) を求め、切り捨てる"],
#  "引数":{"area_m2":"畑の面積（平方メートル）","spacing_cm":"株の間隔（センチメートル）"},
#  "戻り値":{"株数":"株数（整数、株）"},
#  "副作用":{},
#  "エラー":"数値でない、範囲外（面積 0.1〜1000、間隔 5〜200）の時は ValueError"}
def planting_plant_count(area_m2, spacing_cm):
    area = _to_frac(area_m2, "面積")
    spacing = _to_frac(spacing_cm, "株の間隔")
    _check_range(area, _AREA_MIN, _AREA_MAX, "面積")
    _check_range(spacing, _SPACING_MIN, _SPACING_MAX, "株の間隔")

    # 分数のまま計算し、切り捨てで株数を得る（誤差で一株減らないようにする）
    count = area * _CM2_PER_M2 / (spacing * spacing)
    return math.floor(count)


# {"責務":{"planting_plant_count_display":"株数に単位を付けた日本語の表示文を作る"},
#  "処理":["株数を整数として扱う","「N 株」の形にする"],
#  "引数":{"count":"株数（整数）"},
#  "戻り値":{"表示":"表示文（例: 「11 株」）"},
#  "エラー":"整数でない、負の時は ValueError"}
def planting_plant_count_display(count):
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("株数は 0 以上の整数で指定してください")
    return f"{count} 株"
