# 網戸の寸法（ミリメートル）を窓の内寸の幅と高さから求める（U5205）。
# 設計書の式「幅は内寸から 20 ミリメートル、高さは内寸から 15 ミリメートルを差し引く」に従う。
# 判断（設計書に無い値の仮決め）:
#   - 内寸の幅と高さは 1 ミリメートル以上 5000 ミリメートル以下とする。
#   - 差し引いた結果が 0 以下になる時は網戸を作れないため拒否する。
# 外部への通信・ファイルの書き込み・保存は行わない。
# {"責務":{"module":"網戸の寸法を、窓の内寸から決まった差し引きで求める"},
#  "処理":["_require_number: 値が bool を除く有限の数で、範囲内か確かめる","screen_mesh_size: 内寸から幅 20・高さ 15 を差し引き、結果が正か確かめる"],
#  "補足":"範囲外や数でない入力、差し引いた結果が 0 以下の時は ValueError で拒否する。"}

import math

# 内寸の有効範囲（ミリメートル）
INNER_MIN_MM = 1.0
INNER_MAX_MM = 5000.0
# 幅と高さから差し引く量（ミリメートル）
WIDTH_DEDUCT_MM = 20.0
HEIGHT_DEDUCT_MM = 15.0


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


# {"責務":{"screen_mesh_size":"窓の内寸から網戸の幅と高さ（ミリメートル）を差し引きで求めて返す"},
#  "処理":["内寸の幅と高さを範囲で確かめる","幅から 20 ミリメートル、高さから 15 ミリメートルを差し引く","差し引いた結果が正か確かめる","幅と高さを辞書で返す"],
#  "引数":{"inner_width_mm":"窓の内寸の幅（ミリメートル、1 以上 5000 以下）","inner_height_mm":"窓の内寸の高さ（ミリメートル、1 以上 5000 以下）"},
#  "戻り値":{"size":"網戸の寸法の辞書。キーは width_mm と height_mm（ミリメートル、float）"},
#  "エラー":"内寸が数でない、有限でない、範囲外の時、または差し引いた結果が 0 以下の時は ValueError"}
def screen_mesh_size(inner_width_mm, inner_height_mm):
    # 両方の内寸を確かめる
    width = _require_number(inner_width_mm, "内寸の幅", INNER_MIN_MM, INNER_MAX_MM)
    height = _require_number(inner_height_mm, "内寸の高さ", INNER_MIN_MM, INNER_MAX_MM)

    # 差し引いた結果が正であることを確かめる
    mesh_width = width - WIDTH_DEDUCT_MM
    mesh_height = height - HEIGHT_DEDUCT_MM
    if mesh_width <= 0 or mesh_height <= 0:
        raise ValueError("内寸が小さすぎて網戸の寸法を作れません")

    return {"width_mm": mesh_width, "height_mm": mesh_height}
