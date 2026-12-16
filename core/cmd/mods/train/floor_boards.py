# 床の面積から板の枚数を出す（U4506）。部屋と板の寸法（cm）と余裕の割合を引数で受け取り、必要な枚数を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"部屋の面積と板の面積から必要な板の枚数を求める"},
#  "処理":["_to_fraction: 数値を検査して誤差のない分数にする","boards_needed: 部屋の面積に余裕の割合を足し、板の面積で割って切り上げる"],
#  "補足":"余裕の割合は廃材を見込む率で、0.1 は一割を意味する。既定は 0（余裕なし）で、推測の値は入れない。"}
import math
from fractions import Fraction


# {"責務":{"_to_fraction":"数値を検査し、誤差のない分数にする"},
#  "処理":["bool と数値以外を拒否する","無限大と NaN を拒否する","文字列経由で分数にし、十進数の値を誤差なく扱う"],
#  "引数":{"value":"検査する数値","name":"エラー文に出す項目名"},
#  "戻り値":{"分数":"検査済みの値を表す Fraction"},
#  "エラー":"数値でない、bool、無限大、NaN の時は ValueError"}
def _to_fraction(value, name):
    # bool は int の仲間だが、寸法としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    return Fraction(str(value))


# {"責務":{"boards_needed":"部屋の面積に余裕の割合を足し、板の枚数を切り上げて求める"},
#  "処理":["各寸法を検査する","部屋の面積と板の面積を求める","部屋の面積に（1 + 余裕の割合）を掛けて板の面積で割る","小数を切り上げて枚数にする"],
#  "引数":{"room_width":"部屋の幅（cm）","room_depth":"部屋の奥行き（cm）","board_width":"板の幅（cm）","board_length":"板の長さ（cm）","margin_ratio":"廃材の余裕の割合（0 以上、既定は 0）"},
#  "戻り値":{"枚数":"必要な板の枚数（整数）"},
#  "エラー":"寸法が数値でない、0 以下、余裕の割合が負の時は ValueError"}
def boards_needed(room_width, room_depth, board_width, board_length, margin_ratio=0):
    # 寸法を誤差のない分数にし、0 以下や負の値を拒否する
    room_w = _to_fraction(room_width, "部屋の幅")
    room_d = _to_fraction(room_depth, "部屋の奥行き")
    board_w = _to_fraction(board_width, "板の幅")
    board_l = _to_fraction(board_length, "板の長さ")
    margin = _to_fraction(margin_ratio, "余裕の割合")
    if room_w <= 0 or room_d <= 0 or board_w <= 0 or board_l <= 0:
        raise ValueError("寸法は 0 より大きい値で指定してください")
    if margin < 0:
        raise ValueError("余裕の割合は 0 以上で指定してください")

    # 余裕の割合は面積に足してから枚数を割り出す（枚数を切り上げた後に足すと意味が変わる）
    room_area = room_w * room_d
    board_area = board_w * board_l
    needed = room_area * (1 + margin) / board_area

    # 板は一部でも一枚として数えるので、切り上げる
    return math.ceil(needed)
