# 球根を植える深さを出す（U4507）。球根の高さ（cm）を引数で受け取り、植える深さの目安の範囲を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"球根の高さから植える深さの目安（高さの二倍から三倍）を求める"},
#  "処理":["_to_fraction: 高さを検査して誤差のない分数にする","bulb_depth_cm: 高さの二倍を最小、三倍を最大にする"],
#  "補足":"目安は範囲で返し、一つの値に丸めない。"}
import math
from fractions import Fraction


# {"責務":{"_to_fraction":"数値を検査し、誤差のない分数にする"},
#  "処理":["bool と数値以外を拒否する","無限大と NaN を拒否する","文字列経由で分数にする"],
#  "引数":{"value":"検査する数値","name":"エラー文に出す項目名"},
#  "戻り値":{"分数":"検査済みの値を表す Fraction"},
#  "エラー":"数値でない、bool、無限大、NaN の時は ValueError"}
def _to_fraction(value, name):
    # bool は寸法として意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    return Fraction(str(value))


# {"責務":{"bulb_depth_cm":"球根の高さから植える深さの目安の範囲（二倍から三倍）を求める"},
#  "処理":["高さを検査し、0 以下を拒否する","高さの二倍を最小値、三倍を最大値とする","float に変換して辞書で返す"],
#  "引数":{"height_cm":"球根の高さ（cm）、0 より大きい数値"},
#  "戻り値":{"最小":"植える深さの最小（cm）","最大":"植える深さの最大（cm）"},
#  "エラー":"高さが数値でない、または 0 以下の時は ValueError"}
def bulb_depth_cm(height_cm):
    height = _to_fraction(height_cm, "球根の高さ")
    if height <= 0:
        raise ValueError("球根の高さは 0 より大きい値で指定してください")

    # 目安は高さの二倍から三倍の範囲とする
    return {"最小": float(height * 2), "最大": float(height * 3)}
