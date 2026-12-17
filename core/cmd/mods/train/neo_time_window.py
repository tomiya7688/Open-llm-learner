# 時刻が時間枠のいずれかに入っているかを判定する純粋な関数。読み込みやファイル I/O はしない。標準ライブラリのみ。
# 判断: 枠の開始時刻は含み、終了時刻は含まない（例 9:00〜10:00 は 10:00 を含まない）
# 判断: 開始と終了が同じ時刻の枠は終日の枠とみなし、どの時刻でも True にする
# 判断: 終了が開始より前の枠は日をまたぐ枠とみなす（例 22:00〜06:00 は 22:00 以降か 06:00 より前）
# 判断: 枠は (開始時, 開始分, 終了時, 終了分) の tuple または list で、要素は int（bool は不可）
# 判断: windows が空の時は False を返す（どの枠にも入らないとみなす）


# {"責務":{"_check_clock_value":"時または分の値が int で、指定の範囲に入るかを確かめる"},
#  "処理":["値が bool でなく int か確かめる","範囲外なら ValueError にする"],
#  "引数":{"name":"エラー文に出す項目名","value":"確かめる値","low":"許す最小値（含む）","high":"許す最大値（含む）"},
#  "戻り値":"なし（問題があれば例外を送出する）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"値が int でない、または bool の時","ValueError":"値が範囲外の時"},
#  "補足":["時は 0〜23、分は 0〜59 を使う"]}
def _check_clock_value(name, value, low, high):
    # bool は int の一種だが、時刻としては意味がないので型違いとして止める
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は int で指定してください")
    if value < low or value > high:
        raise ValueError(name + " は " + str(low) + " から " + str(high) + " の範囲で指定してください")


# {"責務":{"in_window":"現在時刻が、指定の時間枠のいずれかに入っているかを返す"},
#  "処理":["現在時刻の時と分を確かめる","windows が list か tuple か確かめる","各枠の要素数と値を確かめる","現在時刻を 0 時からの分に変換する","枠ごとに開始と終了の分を求め、入っていれば True を返す","どの枠にも入らなければ False を返す"],
#  "引数":{"now_hour":"現在の時（0〜23）","now_minute":"現在の分（0〜59）","windows":"時間枠の list。各枠は (開始時, 開始分, 終了時, 終了分)"},
#  "戻り値":{"result":"いずれかの枠に入っていれば True、入らない、または windows が空なら False"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"now_hour か now_minute が int でない時、windows が list か tuple でない時、枠が list か tuple でない時、枠の要素が int でない時","ValueError":"時や分が範囲外の時、枠の要素数が 4 でない時"},
#  "補足":["開始と終了が同じ時刻の枠は終日","日をまたぐ枠（終了が開始より前）に対応する"]}
def in_window(now_hour: int, now_minute: int, windows: list[tuple[int, int, int, int]]) -> bool:
    # 現在時刻を検査する
    _check_clock_value("now_hour", now_hour, 0, 23)
    _check_clock_value("now_minute", now_minute, 0, 59)

    # windows の型を確かめる
    if not isinstance(windows, (list, tuple)):
        raise TypeError("windows は list で指定してください")

    # 空の枠一覧は、どの枠にも入らないとして False にする
    if len(windows) == 0:
        return False

    # 現在時刻を 0 時からの分に変換する
    now = now_hour * 60 + now_minute

    for window in windows:
        if not isinstance(window, (list, tuple)):
            raise TypeError("各枠は tuple か list で指定してください")
        if len(window) != 4:
            raise ValueError("各枠は (開始時, 開始分, 終了時, 終了分) の 4 要素にしてください")
        start_hour, start_minute, end_hour, end_minute = window
        _check_clock_value("開始時", start_hour, 0, 23)
        _check_clock_value("開始分", start_minute, 0, 59)
        _check_clock_value("終了時", end_hour, 0, 23)
        _check_clock_value("終了分", end_minute, 0, 59)

        # 枠の開始と終了を 0 時からの分にする
        start = start_hour * 60 + start_minute
        end = end_hour * 60 + end_minute

        # 開始と終了が同じ時刻なら終日の枠
        if start == end:
            return True

        # 日をまたがない枠は、開始を含み終了を含まない範囲で判定する
        if start < end:
            if start <= now < end:
                return True
        else:
            # 日をまたぐ枠は、開始以降か終了より前のどちらかに入ればよい
            if now >= start or now < end:
                return True

    # どの枠にも入らなかった
    return False
