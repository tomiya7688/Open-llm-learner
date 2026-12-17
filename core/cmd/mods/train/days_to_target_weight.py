# 目標の体重までの日数を求める（U5411）。今の体重・目標の体重（キログラム）・週に減らす量を受け取り、かかる日数（日）を返す。
# 判断: 目標の体重も体重と同じ 20〜300 キログラムの範囲にする（設計書に目標の範囲が無いため）。
# 外部への通信・ファイルI/Oは行わない。
# {"責務":{"module":"体重の目標までの日数を切り上げで求め、表示文を作る"},
#  "処理":["_to_frac: 数値を検査して Fraction にする","_check_range: 範囲外や不正な値を拒否する","days_to_target_weight: 差を週の量の 1/7 で割って切り上げる","days_to_target_weight_display: 日数に単位を付けた表示文を作る"],
#  "補足":"週の量は 1 週間の減量なので、1 日あたりの量は週の量 ÷ 7 になる。"}
import math
from fractions import Fraction

# 体重の範囲（キログラム）と週に減らす量の範囲（キログラム）
_WEIGHT_MIN = Fraction(20)
_WEIGHT_MAX = Fraction(300)
_WEEKLY_MIN = Fraction(1, 20)
_WEEKLY_MAX = Fraction(1)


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


# {"責務":{"days_to_target_weight":"今の体重から目標の体重までにかかる日数を切り上げで求める"},
#  "処理":["各値を検査して分数にする","今の体重が目標以下なら 0 を返す","減らす量 ÷ (週の量 ÷ 7) を求め、切り上げる"],
#  "引数":{"current_kg":"今の体重（キログラム）","target_kg":"目標の体重（キログラム）","weekly_kg":"週に減らす量（キログラム）"},
#  "戻り値":{"日数":"かかる日数（整数、日）"},
#  "副作用":{},
#  "エラー":"数値でない、範囲外（体重 20〜300、週の量 0.05〜1.0）の時は ValueError"}
def days_to_target_weight(current_kg, target_kg, weekly_kg):
    current = _to_frac(current_kg, "今の体重")
    target = _to_frac(target_kg, "目標の体重")
    weekly = _to_frac(weekly_kg, "週の量")
    _check_range(current, _WEIGHT_MIN, _WEIGHT_MAX, "今の体重")
    _check_range(target, _WEIGHT_MIN, _WEIGHT_MAX, "目標の体重")
    _check_range(weekly, _WEEKLY_MIN, _WEEKLY_MAX, "週の量")

    # 既に目標以下なら、かかる日数は 0 日
    if current <= target:
        return 0

    # 1 日あたりの量は週の量 ÷ 7 なので、差に 7 を掛けて週の量で割る（分数のまま計算して誤差を避ける）
    days = (current - target) * 7 / weekly
    return math.ceil(days)


# {"責務":{"days_to_target_weight_display":"日数に単位を付けた日本語の表示文を作る"},
#  "処理":["日数を整数として扱う","「N 日」の形にする"],
#  "引数":{"days":"日数（整数）"},
#  "戻り値":{"表示":"表示文（例: 「12 日」）"},
#  "エラー":"整数でない、負の時は ValueError"}
def days_to_target_weight_display(days):
    if isinstance(days, bool) or not isinstance(days, int) or days < 0:
        raise ValueError("日数は 0 以上の整数で指定してください")
    return f"{days} 日"
