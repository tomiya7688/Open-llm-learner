# 行列の待ち時間の目安を出す（U4420）。前に並ぶ人数・一人あたりの分・窓口の数から、待ち時間の分を求める。
# 窓口は 1 以上の整数だけを受け付け、結果は切り上げて整数の分で返す。換算は Decimal で行う。標準ライブラリだけを使う。
# {"責務":{"module":"行列の待ち時間の目安（分）を求める"},
#  "処理":["_to_people: 0 以上の整数か検査する","_to_minutes_each: 0 以上の有限な数か検査する","_to_windows: 1 以上の整数か検査する","wait_minutes: 人数と分を掛け、窓口の数で割って切り上げる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math
from decimal import ROUND_CEILING, Decimal


# {"責務":{"_to_people":"0 以上の整数（人数）か検査する"},
#  "処理":["bool を除外する","整数でなければ ValueError にする","負の値なら ValueError にする"],
#  "引数":{"value":"検査する人数"},
#  "戻り値":{"int":"検査済みの人数"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"整数でない時、負の時"}}
def _to_people(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("人数は整数で指定してください")
    if value < 0:
        raise ValueError("人数は 0 以上にしてください")
    return value


# {"責務":{"_to_minutes_each":"一人あたりの分が 0 以上の有限な数か検査する"},
#  "処理":["bool を除外する","数でなければ ValueError にする","有限でない値や負の値を ValueError にする"],
#  "引数":{"value":"検査する一人あたりの分"},
#  "戻り値":{"Decimal":"検査済みの分数"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"数でない時、有限でない時、負の時"}}
def _to_minutes_each(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("一人あたりの分は数で指定してください")
    if not math.isfinite(value):
        raise ValueError("一人あたりの分は有限な数で指定してください")
    if value < 0:
        raise ValueError("一人あたりの分は 0 以上にしてください")
    # 浮動小数の誤差を避けるため、文字列経由で Decimal にする
    return Decimal(str(value))


# {"責務":{"_to_windows":"1 以上の整数（窓口の数）か検査する"},
#  "処理":["bool を除外する","整数でなければ ValueError にする","1 未満なら ValueError にする"],
#  "引数":{"value":"検査する窓口の数"},
#  "戻り値":{"int":"検査済みの窓口の数"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"整数でない時、1 未満の時"}}
def _to_windows(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("窓口の数は整数で指定してください")
    if value < 1:
        raise ValueError("窓口の数は 1 以上にしてください")
    return value


# {"責務":{"wait_minutes":"行列の待ち時間の目安（分）を求める"},
#  "処理":["各引数を検査する","人数と一人あたりの分を掛ける","窓口の数で割り、小数を切り上げて整数にする"],
#  "引数":{"people_ahead":"前に並ぶ人数（0 以上の整数）","minutes_each":"一人あたりの分（0 以上の数）","windows":"窓口の数（1 以上の整数）"},
#  "戻り値":{"int":"待ち時間の目安（分、切り上げ）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"いずれかの引数が不正な時"}}
def wait_minutes(people_ahead, minutes_each, windows):
    people = _to_people(people_ahead)
    each = _to_minutes_each(minutes_each)
    count = _to_windows(windows)
    # 総分を窓口の数で割り、小数は切り上げる
    total = Decimal(people) * each
    result = (total / Decimal(count)).to_integral_value(rounding=ROUND_CEILING)
    return int(result)
