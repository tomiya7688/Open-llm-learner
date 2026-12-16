# 板材の取り数（U4802）。一枚の板から取れる部材の数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"板の寸法と部材の寸法、刃の幅から一枚の板の取り数を求める"},
#  "処理":["_check_length: 寸法が数値で有限かつ条件を満たすか確かめる","board_cut_count: 長さ方向と幅方向の取り数を切り捨てで求め、掛け合わせる"],
#  "補足":"判断（仮）: 取り数は長さ方向と幅方向の取り数の積とする。幅方向は部材の幅が板の幅より大きい時に 0 になる。刃の幅は部材ごとに一回分を加える。設計書の「板の長さを割る」規則は、幅方向が一列に収まる場合（部材の幅と板の幅が同じ）に一致する。"}

import math


# {"責務":{"_check_length":"寸法が数値で有限か、かつ下限を満たすか確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる寸法（センチメートル）","name":"エラー文に使う寸法の名前","minimum":"許す下限の値"},
#  "エラー":"数値でない、有限でない、または下限より小さい時は ValueError"}
def _check_length(value, name, minimum):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan や無限大は寸法として扱わない
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数値で指定してください")
    if value < minimum:
        raise ValueError(name + "は " + str(minimum) + " 以上で指定してください")


# {"責務":{"board_cut_count":"板の寸法と部材の寸法、刃の幅から一枚の板の取り数を切り捨てで求める"},
#  "処理":["板と部材と刃の幅の寸法を確かめる","長さ方向の取り数を、板の長さを部材の長さと刃の幅の和で割って切り捨てる","幅方向の取り数を同じ方法で求める","両方の取り数を掛けて返す"],
#  "引数":{"board_length":"板の長さ（センチメートル）","board_width":"板の幅（センチメートル）","part_length":"部材の長さ（センチメートル）","part_width":"部材の幅（センチメートル）","kerf":"刃の幅（センチメートル）、0 以上"},
#  "戻り値":{"count":"取れる部材の数（0 以上の整数）"},
#  "エラー":"寸法が数値でない、負、または部材の寸法が 0 以下の時は ValueError",
#  "補足":["部材が板より大きい時は、切り捨ての結果が 0 になる"]}
def board_cut_count(board_length, board_width, part_length, part_width, kerf):
    # 板・部材・刃の幅の寸法を確かめる（板と刃は 0 でもよいが、部材は 0 より大きいこと）
    _check_length(board_length, "板の長さ", 0)
    _check_length(board_width, "板の幅", 0)
    _check_length(part_length, "部材の長さ", 0)
    _check_length(part_width, "部材の幅", 0)
    _check_length(kerf, "刃の幅", 0)
    if part_length <= 0 or part_width <= 0:
        raise ValueError("部材の寸法は 0 より大きくしてください")
    # 長さ方向：板の長さを、部材の長さと刃の幅の和で割って切り捨てる
    lengthwise = math.floor((board_length + kerf) / (part_length + kerf))
    # 幅方向：板の幅を、部材の幅と刃の幅の和で割って切り捨てる
    widthwise = math.floor((board_width + kerf) / (part_width + kerf))
    # 負になることはないが、部材が板より大きい時は 0 にする
    return max(0, lengthwise) * max(0, widthwise)
