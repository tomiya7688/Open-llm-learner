# 階段の段数と一段の高さから階段の高さを出す（U4503）。段数と一段の高さを引数で受け取り、高さ（cm）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"段数と一段の高さから階段の高さ（cm）を求める"},
#  "処理":["stair_height: 段数が一以上の整数か、一段の高さが 0 以上の数か確かめ、掛けて返す"],
#  "補足":"段数は整数で一以上とする。一段の高さは 0 以上の数で、負の値は拒否する。"}


# {"責務":{"stair_height":"段数に一段の高さを掛けて階段の高さ（cm）を求める"},
#  "処理":["段数が bool でなく一以上の整数か確かめる","一段の高さが bool でなく 0 以上の有限の数か確かめる","段数に一段の高さを掛けて返す"],
#  "引数":{"steps":"段数（一以上の整数）","rise_cm":"一段の高さ（cm、0 以上の数）"},
#  "戻り値":{"height_cm":"階段の高さ（cm）"},
#  "エラー":"段数が整数でない、一未満、一段の高さが数値でない、負、または有限でない時は ValueError"}
def stair_height(steps, rise_cm):
    # bool は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise ValueError("段数は整数で指定してください")
    if steps < 1:
        raise ValueError("段数は一以上にしてください")

    if isinstance(rise_cm, bool) or not isinstance(rise_cm, (int, float)):
        raise ValueError("一段の高さは数値で指定してください")
    if rise_cm != rise_cm or rise_cm in (float("inf"), float("-inf")):
        raise ValueError("一段の高さは有限の数にしてください")
    if rise_cm < 0:
        raise ValueError("一段の高さは 0 以上にしてください")

    # 段数に一段の高さを掛けて全体の高さにする
    return steps * rise_cm
