# 食パンの一次発酵時間（分）を室温と生地の重さから求める（U5201）。
# 設計書の式「基準の 60 分を、室温が 25 度より 2 度上がるごとに半分にし、生地の重さが 500 グラムを超えた分を比例で足す」に従う。
# 判断（設計書に無い値の仮決め）:
#   - 室温の有効範囲は 0 度以上 45 度以下とする。
#   - 生地の重さの有効範囲は 1 グラム以上 5000 グラム以下とする。
#   - 500 グラムを超えた分は、100 グラムごとに 1 分を足す（1 グラムあたり 0.01 分）。
#   - 室温が 25 度以下の時は半分にしない（基準の 60 分のまま）。
#   - 結果は小数第 1 位に丸める。
# 外部への通信・ファイルの書き込み・保存は行わない。
# {"責務":{"module":"食パンの一次発酵時間を、室温と生地の重さから式で求める"},
#  "処理":["_require_number: 値が bool を除く有限の数で、範囲内か確かめる","bread_first_proof: 室温と生地の重さを確かめ、式で分を求める"],
#  "補足":"範囲外や数でない入力は ValueError で拒否する。関数の中で現在の時刻や外部の値を使わない。"}

import math

# 基準の発酵時間（分）
BASE_MINUTES = 60.0
# 室温の基準（摂氏）。これを超えた分で発酵時間を半分にする
BASE_ROOM_C = 25.0
# 半分にする室温の幅（摂氏）
HALVING_STEP_C = 2.0
# 追加を始める生地の重さ（グラム）
BASE_DOUGH_G = 500.0
# 生地の重さの超過 1 グラムあたりに足す分
MINUTES_PER_EXTRA_G = 0.01
# 室温の有効範囲（摂氏）
ROOM_MIN_C = 0.0
ROOM_MAX_C = 45.0
# 生地の重さの有効範囲（グラム）
DOUGH_MIN_G = 1.0
DOUGH_MAX_G = 5000.0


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


# {"責務":{"bread_first_proof":"室温と生地の重さから食パンの一次発酵時間（分）を式で求めて返す"},
#  "処理":["室温と生地の重さを範囲で確かめる","室温が 25 度を超えた分を 2 度ごとに半分にする","生地の重さが 500 グラムを超えた分を比例で足す","小数第 1 位に丸めて返す"],
#  "引数":{"room_temp_c":"室温（摂氏、0 以上 45 以下）","dough_g":"生地の重さ（グラム、1 以上 5000 以下）"},
#  "戻り値":{"minutes":"一次発酵の時間（分、小数第 1 位に丸めた float）"},
#  "エラー":"室温か生地の重さが数でない、有限でない、範囲外の時は ValueError"}
def bread_first_proof(room_temp_c, dough_g):
    # 先に両方の入力を確かめ、不正な値で計算しないようにする
    room = _require_number(room_temp_c, "室温", ROOM_MIN_C, ROOM_MAX_C)
    dough = _require_number(dough_g, "生地の重さ", DOUGH_MIN_G, DOUGH_MAX_G)

    # 室温が 25 度を超えた分を 2 度ごとに半分にする（25 度以下は半分にしない）
    over_room = max(0.0, room - BASE_ROOM_C)
    halvings = over_room / HALVING_STEP_C
    minutes = BASE_MINUTES * (0.5 ** halvings)

    # 生地の重さが 500 グラムを超えた分を比例で足す
    over_dough = max(0.0, dough - BASE_DOUGH_G)
    minutes += over_dough * MINUTES_PER_EXTRA_G

    return round(minutes, 1)
