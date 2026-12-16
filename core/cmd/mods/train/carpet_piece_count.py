# カーペットの枚数（U5017）。部屋の寸法とカーペットの幅から、必要な枚数と継ぎ目の数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"部屋の縦と横、カーペットの幅から必要な枚数と継ぎ目の数を求める"},
#  "処理":["_check_positive: 寸法が数値で有限かつ 0 より大きいかを確かめる","carpet_piece_count: 幅の方向に並べる枚数を切り上げ、継ぎ目の数は枚数から一を引く"],
#  "補足":"判断（仮）: 一枚は幅がカーペットの幅、長さが部屋の縦に合わせた長さとする。並べる方向は部屋の横とし、枚数は部屋の横をカーペットの幅で割って切り上げる。そのため部屋の縦は枚数に影響せず、切る長さとして表示に使う。単位は枚。"}

import math


# {"責務":{"_check_positive":"寸法が数値で有限かつ 0 より大きいかを確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","0 以下を拒否する"],
#  "引数":{"value":"確かめる寸法（センチメートル）","name":"エラー文に使う寸法の名前"},
#  "エラー":"数値でない、有限でない、または 0 以下の時は ValueError"}
def _check_positive(value, name):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数値で指定してください")
    if value <= 0:
        raise ValueError(name + "は 0 より大きくしてください")


# {"責務":{"carpet_piece_count":"部屋の寸法とカーペットの幅から、必要な枚数と継ぎ目の数を求める"},
#  "処理":["三つの寸法を確かめる","部屋の横をカーペットの幅で割って切り上げ、枚数とする","継ぎ目の数を枚数から一を引いて求める","枚数と継ぎ目の数の表示の文を作る"],
#  "引数":{"room_length":"部屋の縦（センチメートル）、0 より大きい","room_width":"部屋の横（センチメートル）、0 より大きい","carpet_width":"カーペットの幅（センチメートル）、0 より大きい"},
#  "戻り値":{"pieces":"必要な枚数（1 以上の整数）","seams":"継ぎ目の数（0 以上の整数）","unit":"単位（枚）","text":"表示の文"},
#  "エラー":"寸法が数値でない、有限でない、または 0 以下の時は ValueError",
#  "補足":["部屋の横がカーペットの幅以下なら一枚で足り、継ぎ目は 0 になる"]}
def carpet_piece_count(room_length, room_width, carpet_width):
    _check_positive(room_length, "部屋の縦")
    _check_positive(room_width, "部屋の横")
    _check_positive(carpet_width, "カーペットの幅")
    # 幅の方向に並べる枚数を切り上げる
    pieces = math.ceil(room_width / carpet_width)
    # 継ぎ目は隣り合う枚数の間にできるので、枚数から一を引く
    seams = pieces - 1
    text = "必要な枚数は " + str(pieces) + " 枚（継ぎ目 " + str(seams) + " か所）"
    return {"pieces": pieces, "seams": seams, "unit": "枚", "text": text}
