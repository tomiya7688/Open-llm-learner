# 勤務時間の合計を分で求める（U4403）。出勤と退勤の時刻（HH:MM）と休憩の分の一覧から合計を出す。
# 外部への通信・保存は行わない。退勤が出勤より前の時は日をまたいだものとして翌日に数える。
# {"責務":{"module":"出勤・退勤の時刻と休憩から、勤務時間の合計（分）を求める"},
#  "処理":["_parse_time: HH:MM の文字列を、0 時からの分に変換する","_check_breaks: 休憩の分が 0 以上の整数の一覧か検査する","total_work_minutes: 勤務の分を求め、休憩を引く"],
#  "補足":"退勤と出勤が同じ時刻の時は 0 分として扱う。日をまたぐのは退勤が出勤より前の時だけとする。"}

_MINUTES_PER_DAY = 24 * 60


# {"責務":{"_parse_time":"HH:MM の文字列を、0 時からの分に変換する"},
#  "処理":["文字列が HH:MM の形か確かめる","時（0〜23）と分（0〜59）の範囲を確かめる"],
#  "引数":{"text":"HH:MM の文字列"},
#  "戻り値":{"分":"0 時からの分（整数）"},
#  "エラー":"形式が違う、または範囲外の時は ValueError"}
def _parse_time(text):
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        raise ValueError("時刻は HH:MM の文字列で指定してください")
    hh, mm = text[:2], text[3:]
    # 数字以外（符号や空白など）が混ざる時は拒否する
    if not (hh.isdigit() and mm.isdigit()):
        raise ValueError("時刻は HH:MM の数字で指定してください")
    hour, minute = int(hh), int(mm)
    if hour > 23 or minute > 59:
        raise ValueError("時刻の範囲は 00:00〜23:59 です")
    return hour * 60 + minute


# {"責務":{"_check_breaks":"休憩の分が、0 以上の整数の一覧か検査する"},
#  "引数":{"breaks":"休憩の分の一覧"},
#  "エラー":"一覧でない、要素が整数でない、または負の値の時は ValueError"}
def _check_breaks(breaks):
    if not isinstance(breaks, (list, tuple)):
        raise ValueError("休憩は分の一覧で指定してください")
    for minute in breaks:
        # bool は int の一種なので、分としては拒否する
        if isinstance(minute, bool) or not isinstance(minute, int):
            raise ValueError("休憩の分は整数で指定してください")
        if minute < 0:
            raise ValueError("休憩の分は 0 以上で指定してください")


# {"責務":{"total_work_minutes":"出勤と退勤の時刻から勤務の分を求め、休憩の分を引いた合計を返す"},
#  "処理":["時刻と休憩を検査する","退勤が出勤より前なら翌日の時刻として一日分を足す","勤務の分から休憩の合計を引く","休憩が勤務の分より長ければ拒否する"],
#  "引数":{"start":"出勤の時刻（HH:MM）","end":"退勤の時刻（HH:MM）","breaks":"休憩の分の一覧（整数）"},
#  "戻り値":{"分":"休憩を引いた勤務時間の合計（整数）"},
#  "エラー":"時刻の形式が不正、休憩の値が不正、または休憩が勤務時間より長い時は ValueError"}
def total_work_minutes(start, end, breaks):
    start_min = _parse_time(start)
    end_min = _parse_time(end)
    _check_breaks(breaks)

    # 退勤が出勤より前なら、日をまたいで翌日の退勤として数える
    if end_min < start_min:
        span = end_min + _MINUTES_PER_DAY - start_min
    else:
        span = end_min - start_min

    # 休憩の合計が勤務の分を超える時は、負の値を返さずに拒否する
    break_total = sum(breaks)
    if break_total > span:
        raise ValueError("休憩が勤務時間より長くなっています")

    return span - break_total
