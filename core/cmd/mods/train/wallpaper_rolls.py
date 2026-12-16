# 壁の寸法と壁紙のロールから必要なロール数を出す（U4505）。引数の寸法（cm）から必要なロール数を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"壁の幅と高さ、ロールの幅と長さ、柄の繰り返しから必要なロール数を求める"},
#  "処理":["_check_length: 寸法が数値で条件を満たすか確かめる","wallpaper_count: 柄合わせの分を高さに足し、切る本数とロール一本の本数を求めて切り上げる"],
#  "補足":"柄の繰り返しは 0 以上で、0 の時は柄合わせの分を足さない。一本の長さが一枚分に足りない時は拒否する。"}
import math


# {"責務":{"_check_length":"寸法の値が数値で、条件を満たすか確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","最小値以上か確かめる"],
#  "引数":{"value":"確かめる寸法（cm）","name":"エラー文に出す項目名","minimum":"許す最小値（0 以上か 0 より大きいかの判断に使う下限）","strict":"True なら最小値を含まず、False なら含む"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または条件を満たさない時は ValueError"}
def _check_length(value, name, minimum, strict):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    # strict なら最小値は含まない（0 より大きい必要がある項目）
    if (value <= minimum) if strict else (value < minimum):
        raise ValueError(name + "の条件を満たしていません")
    return value


# {"責務":{"wallpaper_count":"壁の寸法と壁紙のロールから、柄合わせの分を足した必要なロール数を求める"},
#  "処理":["各寸法を検査する","柄合わせの分を高さに足して一本の長さにする","壁の幅をロールの幅で割って切り上げ、必要な本数を求める","ロール一本から取れる本数を求め、0 なら拒否する","必要な本数をロール一本の本数で割って切り上げる"],
#  "引数":{"wall_width_cm":"壁の幅（cm、正の数）","wall_height_cm":"壁の高さ（cm、正の数）","roll_width_cm":"ロールの幅（cm、正の数）","roll_length_cm":"ロールの長さ（cm、正の数）","repeat_cm":"柄の繰り返し（cm、0 以上）"},
#  "戻り値":{"rolls":"必要なロール数（整数）"},
#  "エラー":"寸法が数値でない、条件を満たさない、またはロール一本で一枚分の長さが取れない時は ValueError"}
def wallpaper_count(wall_width_cm, wall_height_cm, roll_width_cm, roll_length_cm, repeat_cm):
    _check_length(wall_width_cm, "壁の幅", 0, True)
    _check_length(wall_height_cm, "壁の高さ", 0, True)
    _check_length(roll_width_cm, "ロールの幅", 0, True)
    _check_length(roll_length_cm, "ロールの長さ", 0, True)
    _check_length(repeat_cm, "柄の繰り返し", 0, False)

    # 柄合わせの分を高さに足して、一本あたりの長さにする
    strip_length = wall_height_cm + repeat_cm

    # 壁の幅を覆うのに必要な本数（ロールの幅ごとに切り上げる）
    strips = math.ceil(wall_width_cm / roll_width_cm)

    # ロール一本から取れる本数。一枚分が入らないなら作れないので拒否する
    strips_per_roll = math.floor(roll_length_cm / strip_length)
    if strips_per_roll < 1:
        raise ValueError("ロール一本の長さが一枚分に足りません")

    # 必要な本数をロール一本の本数で割り、ロール数に切り上げる
    return math.ceil(strips / strips_per_roll)
