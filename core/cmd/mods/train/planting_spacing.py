# 植え付けの間隔（U4804）。畝の長さと株間から、植える本数と端からの距離を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"畝の長さと株間から、植える本数と両端からの距離を求める"},
#  "処理":["_check_number: 数値で有限か、下限を満たすか確かめる","planting_spacing: 本数を畝の長さを株間で割った商に 1 を足して切り捨てで求め、余りを両端に分ける"],
#  "補足":["判断（仮）: 端からの距離は、畝の余りを両端に等しく分けた片側の長さ（センチメートル、小数第二位まで）とする。設計書に距離の定義が無いため仮に決めた。"]}

import math


# {"責務":{"_check_number":"値が数値で有限か、かつ下限を満たすか確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に使う名前","minimum":"許す下限の値"},
#  "エラー":"数値でない、有限でない、または下限より小さい時は ValueError"}
def _check_number(value, name, minimum):
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # nan や無限大は長さとして扱わない
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数値で指定してください")
    if value < minimum:
        raise ValueError(name + "は " + str(minimum) + " 以上で指定してください")


# {"責務":{"planting_spacing":"畝の長さと株間から、植える本数と両端からの距離を求める"},
#  "処理":["畝の長さは 0 以上、株間は 0 より大きいことを確かめる","本数を、畝の長さを株間で割った商に 1 を足して切り捨てで求める","畝の余りを、本数の間隔の数で割った両端の距離を求める"],
#  "引数":{"row_length":"畝の長さ（センチメートル）、0 以上","spacing":"株間（センチメートル）、0 より大きい"},
#  "戻り値":{"本数":"植える本数（1 以上の整数）","端からの距離":"両端それぞれからの距離（センチメートル、小数第二位まで）"},
#  "エラー":"数値でない、負、または株間が 0 以下の時は ValueError",
#  "補足":["畝が株間より短い時は本数が 1 になり、距離は畝の半分になる"]}
def planting_spacing(row_length, spacing):
    # 畝の長さは 0 以上、株間は 0 より大きいことを確かめる
    _check_number(row_length, "畝の長さ", 0)
    _check_number(spacing, "株間", 0)
    if spacing <= 0:
        raise ValueError("株間は 0 より大きくしてください")
    # 割り算の誤差で切り捨てがずれないように、商を少し丸めてから切り捨てる
    quotient = math.floor(round(row_length / spacing, 9))
    # 株は両端に一本ずつ植えるので、本数は株間の数に 1 を足したもの
    count = quotient + 1
    # 畝の余りを両端に等しく分ける（株間の数は本数 - 1）
    remainder = row_length - (count - 1) * spacing
    end_distance = round(remainder / 2, 2)
    return {"本数": count, "端からの距離": end_distance}
