# 石膏ボードの必要枚数を出す（U5007）。壁と天井の面積、板一枚の面積、端材の割合を引数で受け取り、切り上げた枚数を返す。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"壁と天井の面積から石膏ボードの必要枚数を求める"},
#  "処理":["_check_real: 数値で有限か確かめる","plaster_board_count: 面積を板一枚の面積で割り、端材の割合を足して切り上げる"],
#  "補足":"判断: 端材の割合の既定値は 0.1（板の枚数に 0.1 枚分を足す）とする。面積の合計が 0 の時は 0 枚とする。切り上げの前に 9 桁で丸め、浮動小数の誤差で余分な枚数が出ないようにする。"}
import math


# {"責務":{"_check_real":"値が bool を除く数値で有限かを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_real(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    return value


# {"責務":{"plaster_board_count":"壁と天井の面積と板の面積から、端材を含めた必要枚数を切り上げて返す"},
#  "処理":["面積と板の面積と端材の割合を確かめる","壁と天井の面積を足す","面積を板一枚の面積で割り、端材の割合を足す","9 桁で丸めてから切り上げる"],
#  "引数":{"wall_area_m2":"壁の面積（平方メートル、0 以上）","ceiling_area_m2":"天井の面積（平方メートル、0 以上）","board_area_m2":"板一枚の面積（平方メートル、0 より大きい）","waste_ratio":"端材の割合（枚数、0 以上、既定 0.1）"},
#  "戻り値":{"枚数":"必要な石膏ボードの枚数（整数、単位は枚）"},
#  "エラー":"面積が負、板の面積が 0 以下、端材の割合が負、または数値でない時は ValueError"}
def plaster_board_count(wall_area_m2, ceiling_area_m2, board_area_m2, waste_ratio=0.1):
    _check_real(wall_area_m2, "壁の面積")
    _check_real(ceiling_area_m2, "天井の面積")
    _check_real(board_area_m2, "板一枚の面積")
    _check_real(waste_ratio, "端材の割合")
    if wall_area_m2 < 0 or ceiling_area_m2 < 0:
        raise ValueError("面積は 0 以上の数にしてください")
    if board_area_m2 <= 0:
        raise ValueError("板一枚の面積は 0 より大きい数にしてください")
    if waste_ratio < 0:
        raise ValueError("端材の割合は 0 以上の数にしてください")

    # 面積の合計が 0 なら板は要らない
    total_area = wall_area_m2 + ceiling_area_m2
    if total_area == 0:
        return {"枚数": 0}

    # 面積を板一枚の面積で割り、端材の割合を足してから切り上げる
    raw = total_area / board_area_m2 + waste_ratio

    # 浮動小数の誤差（例: 3.0000000000000004）で枚数が増えないよう 9 桁で丸めてから切り上げる
    count = math.ceil(round(raw, 9))

    return {"枚数": count}
