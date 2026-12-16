# 米の水加減を出す（U4508）。米の合数と水の倍率を引数で受け取り、水の量（ml）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"米の合数と水の倍率から水の量（ml）を求める"},
#  "処理":["_to_fraction: 数値を検査して誤差のない分数にする","rice_water_ml: 一合を 180ml として合数と倍率を掛ける"],
#  "補足":"一合は 180ml とする。水の倍率の既定は 1.2 で、呼び出し側が変えられる。"}
import math
from fractions import Fraction

# 一合の量（ml）。米の計量の基準として固定する
_ML_PER_GO = 180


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


# {"責務":{"rice_water_ml":"米の合数と水の倍率から水の量（ml）を求める"},
#  "処理":["合数と倍率を検査し、0 以下を拒否する","合数に一合の量と倍率を掛ける","float に変換して返す"],
#  "引数":{"go":"米の合数（0 より大きい数値）","ratio":"水の倍率（0 より大きい数値、既定は 1.2）"},
#  "戻り値":{"水の量":"水の量（ml）"},
#  "エラー":"合数や倍率が数値でない、または 0 以下の時は ValueError"}
def rice_water_ml(go, ratio=1.2):
    go_value = _to_fraction(go, "米の合数")
    ratio_value = _to_fraction(ratio, "水の倍率")
    if go_value <= 0:
        raise ValueError("米の合数は 0 より大きい値で指定してください")
    if ratio_value <= 0:
        raise ValueError("水の倍率は 0 より大きい値で指定してください")

    # 一合の量に合数と倍率を掛けて水の量にする
    return float(go_value * _ML_PER_GO * ratio_value)
