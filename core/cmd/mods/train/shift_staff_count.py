# 時間ごとの必要な人数を求める（U5312）。客数と一人が受け持てる客数を引数で受け取り、必要な人数（人）を整数で返す。
# 外部への通信・ファイルI/O・保存は行わない。
# 判断: 客数と受け持てる客数は整数（人）だけを受け付け、小数や bool は ValueError にする。
# {"責務":{"module":"客数と一人の受け持ち数から時間ごとの必要な人数を求める"},
#  "処理":["客数と受け持ち数の型と範囲を検査する","客数 ÷ 受け持ち数を切り上げて人数にする"],
#  "補足":"客数 0 の時は 0 人とし、人を配置しない。"}


# {"責務":{"shift_staff_count":"客数と一人の受け持ち数から必要な人数を求める"},
#  "処理":["客数が 0 以上の整数か確かめる","受け持ち数が 1 以上の整数か確かめる","客数 ÷ 受け持ち数を切り上げる"],
#  "引数":{"customers":"時間ごとの客数（人・0 以上の整数）","per_person":"一人が受け持てる客数（人・1 以上の整数）"},
#  "戻り値":{"staff":"必要な人数（人・整数）"},
#  "エラー":"整数でない、負の値、または受け持ち数が 0 以下の時は ValueError"}
def shift_staff_count(customers, per_person):
    # bool は整数として扱わず、拒否する
    if isinstance(customers, bool) or not isinstance(customers, int) or customers < 0:
        raise ValueError("客数は 0 以上の整数（人）で指定してください")
    if isinstance(per_person, bool) or not isinstance(per_person, int) or per_person < 1:
        raise ValueError("受け持てる客数は 1 以上の整数（人）で指定してください")
    # 切り上げは負の商の床除算で表す（客数 0 なら 0）
    return -(-customers // per_person)


# {"責務":{"shift_staff_label":"必要な人数を表示用の文字列にする"},
#  "処理":["人数を「N人」の形にする"],
#  "引数":{"staff":"必要な人数（人・0 以上の整数）"},
#  "戻り値":{"label":"表示用の文字列（例: 3人）"},
#  "エラー":"整数でない、または負の値の時は ValueError"}
def shift_staff_label(staff):
    # bool は整数として扱わず、拒否する
    if isinstance(staff, bool) or not isinstance(staff, int) or staff < 0:
        raise ValueError("人数は 0 以上の整数（人）で指定してください")
    return f"{staff}人"
