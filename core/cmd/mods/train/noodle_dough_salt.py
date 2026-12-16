# 麺の生地の塩の量（U4825）。粉の重さと塩の割合（％）から、塩の量（グラム）を計算する純粋な関数。
# 判断の記録（設計書に無い値を仮に決めた点）:
#   - 粉の重さはグラムの 0 以上の数を受け付ける。負の値は ValueError にする。
#   - 塩の割合は設計書どおり 0 以上 10 以下（％）を受け付ける。範囲外は ValueError にする。
#   - 結果は小数第一位に丸める（0.1 グラム単位）。
#   - 真偽値・非有限の値は型の誤りとして ValueError にする。
# {"責務":{"module":"粉の重さと塩の割合から麺の生地に入れる塩の量を計算する"}}

import math


# 数値を検査する。真偽値・非数・非有限の値は ValueError を送出する。
# {"責務":{"_require_number":"有限の実数だけを通す"},"処理":"bool と非数を除外し、無限大・NaN を拒否する","引数":{"value":"検査する値","name":"エラー文に出す引数名"},"戻り値":"なし（不正なら例外）","エラー":"ValueError","副作用":"なし"}
def _require_number(value, name):
    # 真偽値は数として扱わないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")


# 粉の重さと塩の割合から、塩の量をグラムで返す。
# {"責務":{"noodle_dough_salt":"粉の重さに塩の割合を掛けて塩の量（グラム）を求める"},"処理":"両引数を検査し、粉の重さに割合（％）を掛けて 100 で割り、小数第一位に丸める","引数":{"flour_g":"粉の重さ（グラム、0 以上）","salt_pct":"塩の割合（％、0 以上 10 以下）"},"戻り値":"塩の量（グラム、小数第一位に丸めた数）","エラー":"引数が数でない、粉の重さが負、塩の割合が 0〜10 の外、または非有限なら ValueError","副作用":"なし"}
def noodle_dough_salt(flour_g, salt_pct):
    _require_number(flour_g, "粉の重さ")
    _require_number(salt_pct, "塩の割合")
    if flour_g < 0:
        raise ValueError("粉の重さは 0 以上で指定してください")
    if salt_pct < 0 or salt_pct > 10:
        raise ValueError("塩の割合は 0 以上 10 以下で指定してください")
    # 割合は百分率なので 100 で割る
    grams = flour_g * salt_pct / 100
    return round(grams, 1)
