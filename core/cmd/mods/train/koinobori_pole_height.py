# 鯉のぼりの竿の高さ（センチメートル）を鯉のぼりの長さと余りの長さから求める（U5204）。
# 設計書の式「鯉のぼりの長さに 1.2 を掛けて余りの長さを足し、整数センチメートルに切り上げる」に従う。
# 判断（設計書に無い値の仮決め）:
#   - 鯉のぼりの長さは 1 センチメートル以上 1000 センチメートル以下とする。
#   - 余りの長さは 0 センチメートル以上 1000 センチメートル以下とする（0 は余り無しとして認める）。
#   - 小数の計算は誤差を避けるため Decimal で行う。
# 外部への通信・ファイルの書き込み・保存は行わない。
# {"責務":{"module":"鯉のぼりの竿の高さを、長さと余りの長さから切り上げで求める"},
#  "処理":["_require_number: 値が bool を除く有限の数で、範囲内か確かめる","koinobori_pole_height: 長さに 1.2 を掛けて余りを足し、切り上げる"],
#  "補足":"範囲外や数でない入力は ValueError で拒否する。結果は整数のセンチメートル。"}

import math
from decimal import Decimal, ROUND_CEILING

# 鯉のぼりの長さの有効範囲（センチメートル）
KOINOBORI_MIN_CM = 1.0
KOINOBORI_MAX_CM = 1000.0
# 余りの長さの有効範囲（センチメートル）
ROPE_MIN_CM = 0.0
ROPE_MAX_CM = 1000.0
# 鯉のぼりの長さに掛ける係数
LENGTH_FACTOR = Decimal("1.2")


# {"責務":{"_require_number":"値が bool を除く有限の数で、指定の範囲内であるか確かめる"},
#  "処理":["bool を除く数か確かめる","有限かどうか確かめる","範囲内か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"下限（含む）","high":"上限（含む）"},
#  "戻り値":{"value":"数として確かめた値（float）"},
#  "エラー":"数でない、有限でない、範囲外の時は ValueError"}
def _require_number(value, name, low, high):
    # bool は数として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or value > high:
        raise ValueError(name + "が範囲外です")
    return float(value)


# {"責務":{"koinobori_pole_height":"鯉のぼりの長さと余りの長さから竿の高さ（センチメートル）を切り上げで求めて返す"},
#  "処理":["長さと余りの長さを範囲で確かめる","長さに 1.2 を掛けて余りを足す","整数センチメートルに切り上げて返す"],
#  "引数":{"koinobori_cm":"鯉のぼりの長さ（センチメートル、1 以上 1000 以下）","rope_cm":"余りの長さ（センチメートル、0 以上 1000 以下）"},
#  "戻り値":{"pole_cm":"竿の高さ（センチメートル、整数）"},
#  "エラー":"長さか余りの長さが数でない、有限でない、範囲外の時は ValueError"}
def koinobori_pole_height(koinobori_cm, rope_cm):
    # 両方の入力を確かめる
    length = _require_number(koinobori_cm, "鯉のぼりの長さ", KOINOBORI_MIN_CM, KOINOBORI_MAX_CM)
    rope = _require_number(rope_cm, "余りの長さ", ROPE_MIN_CM, ROPE_MAX_CM)

    # 長さに 1.2 を掛けて余りを足し、切り上げで整数にする
    total = Decimal(str(length)) * LENGTH_FACTOR + Decimal(str(rope))
    return int(total.to_integral_value(rounding=ROUND_CEILING))
