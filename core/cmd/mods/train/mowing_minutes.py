# 草刈りの時間を求める（U5414）。草を刈る面積（平方メートル）と一分あたりの刈る面積を受け取り、かかる時間（分）を返す。
# 判断: 時間は切り上げて整数の分にする（途中で終わる一分も一分として数えるため）。表示は「N 分」とする。
# 外部への通信・ファイルI/Oは行わない。
# {"責務":{"module":"面積と一分あたりの面積から草刈りの分数を切り上げで求め、表示文を作る"},
#  "処理":["_to_frac: 数値を検査して Fraction にする","_check_range: 範囲外や不正な値を拒否する","mowing_minutes: 面積 ÷ 一分あたりの面積を切り上げる","mowing_minutes_display: 分数に単位を付けた表示文を作る"],
#  "補足":"分数のまま割ることで、浮動小数の誤差で切り上げが一分ずれるのを避ける。"}
import math
from fractions import Fraction

# 面積の範囲（平方メートル）と一分あたりの面積の範囲（平方メートル）
_AREA_MIN = Fraction(1)
_AREA_MAX = Fraction(100000)
_RATE_MIN = Fraction(1)
_RATE_MAX = Fraction(200)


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


# {"責務":{"mowing_minutes":"草を刈る面積と一分あたりの面積から、かかる分数を切り上げで求める"},
#  "処理":["面積と一分あたりの面積を検査して分数にする","面積 ÷ 一分あたりの面積を求める","切り上げて分数とする"],
#  "引数":{"area_m2":"草を刈る面積（平方メートル）","rate_m2_per_min":"一分あたりに刈る面積（平方メートル）"},
#  "戻り値":{"分":"かかる時間（整数、分）"},
#  "副作用":{},
#  "エラー":"数値でない、範囲外（面積 1〜100000、一分あたり 1.0〜200.0）の時は ValueError"}
def mowing_minutes(area_m2, rate_m2_per_min):
    area = _to_frac(area_m2, "面積")
    rate = _to_frac(rate_m2_per_min, "一分あたりの面積")
    _check_range(area, _AREA_MIN, _AREA_MAX, "面積")
    _check_range(rate, _RATE_MIN, _RATE_MAX, "一分あたりの面積")

    # 分数のまま割り、余りがあれば一分増やす
    return math.ceil(area / rate)


# {"責務":{"mowing_minutes_display":"分数に単位を付けた日本語の表示文を作る"},
#  "処理":["分数を整数として扱う","「N 分」の形にする"],
#  "引数":{"minutes":"分数（整数）"},
#  "戻り値":{"表示":"表示文（例: 「34 分」）"},
#  "エラー":"整数でない、負の時は ValueError"}
def mowing_minutes_display(minutes):
    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes < 0:
        raise ValueError("分数は 0 以上の整数で指定してください")
    return f"{minutes} 分"
