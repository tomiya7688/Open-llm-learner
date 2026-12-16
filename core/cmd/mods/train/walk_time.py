# 歩数から時間を出す（U4509）。歩数と一分あたりの歩数を引数で受け取り、かかる時間（分）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"歩数と一分あたりの歩数からかかる時間（分）を求める"},
#  "処理":["_to_fraction: 数値を検査して誤差のない分数にする","steps_to_minutes: 歩数を一分あたりの歩数で割り、切り上げる"],
#  "補足":"一分に満たない時間も一分として数えるため、結果は切り上げた整数になる。"}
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


# {"責務":{"steps_to_minutes":"歩数を一分あたりの歩数で割り、かかる時間（分）を切り上げて求める"},
#  "処理":["歩数が 0 以上の整数か確かめる","一分あたりの歩数が 0 より大きいか確かめる","歩数を一分あたりの歩数で割る","小数を切り上げて分にする"],
#  "引数":{"steps":"歩数（0 以上の整数）","steps_per_minute":"一分あたりの歩数（0 より大きい数値）"},
#  "戻り値":{"分":"かかる時間（分、整数）"},
#  "エラー":"歩数が整数でない、負の時、または一分あたりの歩数が 0 以下の時は ValueError"}
def steps_to_minutes(steps, steps_per_minute):
    # 歩数は数えた数なので、小数や bool を拒否する
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise ValueError("歩数は整数で指定してください")
    if steps < 0:
        raise ValueError("歩数は 0 以上で指定してください")
    rate = _to_fraction(steps_per_minute, "一分あたりの歩数")
    if rate <= 0:
        raise ValueError("一分あたりの歩数は 0 より大きい値で指定してください")

    # 0 割りを避けるため、検査の後に割り算する
    minutes = Fraction(steps) / rate

    # 一分に満たない端数も一分として数えるので切り上げる
    return math.ceil(minutes)
