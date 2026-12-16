# 壁紙の必要なロール数を求める（U5206）。壁の寸法と柄の繰り返しを引数で受け取り、結果を辞書で返す。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 設計書に無い値は次の仮の決めにした: 壁紙一枚の幅は 53 センチメートル、1 ロールの長さは 1000 センチメートル（10 メートル）。
# 引数で差し替えられるので、実際の商品に合わせて呼び出し側が変えられる。
# {"責務":{"module":"壁の寸法と柄の繰り返しから、必要なロール数を求める"},
#  "処理":["_require_number: 数値（真偽値を除く）で、有限で、指定の範囲にあるか確かめる","wallpaper_roll_count: 一枚の高さを柄の繰り返しの倍数に切り上げ、壁の幅を一枚の幅で割って切り上げ、ロールに換算する"],
#  "補足":"柄の繰り返しが 0 の時は柄合わせをしないので、一枚の高さは壁の高さのままにする。1 ロールに入る枚数は、ロールの長さを一枚の長さで割って切り捨てる。"}
import math


# {"責務":{"_require_number":"数値として使える値かを確かめ、範囲外なら拒否する"},
#  "処理":["真偽値・文字列などの数値以外を拒否する","NaN と無限大を拒否する","下限と上限の範囲を確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","minimum":"許す最小値","maximum":"許す最大値（None なら上限なし）","allow_zero":"0 を許すか"},
#  "戻り値":{"float":"確かめた値を浮動小数点数にしたもの"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def _require_number(value, name, minimum, maximum=None, allow_zero=False):
    # 真偽値は数値として扱わない（True を 1 として通さない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    if value < minimum or (value == minimum and not allow_zero):
        raise ValueError(f"{name} が範囲外です")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} が範囲外です")
    return float(value)


# {"責務":{"wallpaper_roll_count":"壁の寸法と柄の繰り返しから、必要なロール数を求める"},
#  "処理":["各引数を確かめる","一枚の高さを柄の繰り返しの倍数に切り上げる（繰り返しが 0 なら壁の高さのまま）","壁の幅を一枚の幅で割って切り上げ、必要な枚数を求める","1 ロールに入る枚数を、ロールの長さを一枚の長さで割って切り捨てて求める","必要な枚数を 1 ロールの枚数で割って切り上げ、ロール数にする"],
#  "引数":{"wall_width_cm":"壁の幅（センチメートル、0 より大きい）","wall_height_cm":"壁の高さ（センチメートル、0 より大きい）","pattern_repeat_cm":"柄の繰り返し（センチメートル、0 以上。0 は柄合わせなし）","strip_width_cm":"壁紙一枚の幅（センチメートル、既定 53）","roll_length_cm":"1 ロールの長さ（センチメートル、既定 1000）"},
#  "戻り値":{"ロール数":"必要なロール数（整数、単位はロール）","表示":"表示用の文字列（例: 2 ロール）"},
#  "エラー":"数値でない、範囲外、または一枚の長さが 1 ロールより長い時は ValueError"}
def wallpaper_roll_count(wall_width_cm, wall_height_cm, pattern_repeat_cm,
                         strip_width_cm=53, roll_length_cm=1000):
    width = _require_number(wall_width_cm, "壁の幅", 0, allow_zero=False)
    height = _require_number(wall_height_cm, "壁の高さ", 0, allow_zero=False)
    repeat = _require_number(pattern_repeat_cm, "柄の繰り返し", 0, allow_zero=True)
    strip_width = _require_number(strip_width_cm, "壁紙一枚の幅", 0, allow_zero=False)
    roll_length = _require_number(roll_length_cm, "1 ロールの長さ", 0, allow_zero=False)

    # 柄合わせがある時は、一枚の高さを柄の繰り返しの倍数に切り上げる
    if repeat > 0:
        strip_length = math.ceil(height / repeat) * repeat
    else:
        strip_length = height

    # 一枚の長さがロールより長いと、ロールから一枚も取れないので拒否する
    strips_per_roll = math.floor(roll_length / strip_length)
    if strips_per_roll < 1:
        raise ValueError("一枚の長さが 1 ロールの長さより長いため、ロールから取れません")

    # 壁の幅を一枚の幅で割って切り上げ、必要な枚数を求める
    strips_needed = math.ceil(width / strip_width)

    # 必要な枚数を 1 ロールの枚数で割って切り上げ、ロール数にする
    rolls = math.ceil(strips_needed / strips_per_roll)
    return {"ロール数": rolls, "表示": f"{rolls} ロール"}
