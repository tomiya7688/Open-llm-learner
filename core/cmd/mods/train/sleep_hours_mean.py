# 就寝と起床の時刻の一覧から、平均の睡眠時間（時間）を出す（U5504）。引数の時刻（HH:MM）の組から平均を返す。
# 外部への通信・保存は行わない。
# 判断: 就寝と起床が同じ時刻なら 0 分として扱い、四捨五入は小数第一位の half-up とする。戻り値は小数第一位までの float（時間）にする。
# {"責務":{"module":"就寝と起床の時刻の一覧から、平均の睡眠時間を求める"},
#  "処理":["_parse_time: HH:MM を分に直す","_check_count: 件数が 1〜31 か確かめる","sleep_hours_mean: 各夜の分を求め、平均を時間にして小数第一位に四捨五入する"],
#  "補足":"起床が就寝より前の時刻なら 0 時を跨いだと見て 1440 分を足す。"}
import re
from decimal import Decimal, ROUND_HALF_UP


# 時刻の形（HH:MM、00:00〜23:59）を表す正規表現
_TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

# 1 日の分数
_MINUTES_PER_DAY = 1440


# {"責務":{"_parse_time":"HH:MM の文字列を、0 時からの分に直す"},
#  "処理":["文字列か確かめる","HH:MM の形か正規表現で確かめる","時 × 60 + 分を返す"],
#  "引数":{"text":"時刻の文字列（HH:MM）","name":"エラー文に出す項目名"},
#  "戻り値":{"minutes":"0 時からの分（0〜1439）"},
#  "エラー":"文字列でない、または HH:MM の形でない時は ValueError"}
def _parse_time(text, name):
    if not isinstance(text, str):
        raise ValueError(name + "は文字列（HH:MM）で指定してください")
    match = _TIME_PATTERN.match(text)
    if match is None:
        raise ValueError(name + "は HH:MM の形（00:00〜23:59）にしてください")
    return int(match.group(1)) * 60 + int(match.group(2))


# {"責務":{"_check_count":"夜の件数が 1〜31 の範囲か確かめ、不正なら拒否する"},
#  "処理":["一覧の長さを測る","1〜31 の範囲か確かめる"],
#  "引数":{"count":"夜の件数"},
#  "戻り値":{"count":"確かめた件数（そのまま返す）"},
#  "エラー":"件数が 1〜31 の範囲外の時は ValueError"}
def _check_count(count):
    if count < 1 or count > 31:
        raise ValueError("件数は 1〜31 にしてください")
    return count


# {"責務":{"sleep_hours_mean":"就寝と起床の時刻の組の一覧から、平均の睡眠時間（時間）を求める"},
#  "処理":["件数を確かめる","各夜の就寝と起床を分に直す","起床 − 就寝を求め、負なら 1440 分を足す","合計を件数で割り、60 で割って時間にする","小数第一位に half-up で四捨五入し、float にして返す"],
#  "引数":{"nights":"就寝と起床の時刻（HH:MM）の組（bed, wake）の一覧。件数は 1〜31"},
#  "戻り値":{"hours":"平均の睡眠時間（時間、小数第一位までの float）"},
#  "副作用":"なし",
#  "エラー":"件数が範囲外、時刻が HH:MM でない、または組の形が正しくない時は ValueError"}
def sleep_hours_mean(nights):
    # 一覧でない入力は拒否する
    if not isinstance(nights, (list, tuple)):
        raise ValueError("就寝と起床の一覧は list か tuple で指定してください")
    _check_count(len(nights))

    total_minutes = 0
    for index, pair in enumerate(nights):
        # 各夜は (就寝, 起床) の 2 つの時刻でなければならない
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError(str(index + 1) + "件目は（就寝, 起床）の組にしてください")
        bed = _parse_time(pair[0], "就寝")
        wake = _parse_time(pair[1], "起床")

        # 起床が就寝より前なら 0 時を跨いでいるので、1 日分を足す
        minutes = wake - bed
        if minutes < 0:
            minutes += _MINUTES_PER_DAY
        total_minutes += minutes

    # 平均を分から時間にし、小数第一位に half-up で四捨五入する
    average_hours = Decimal(total_minutes) / Decimal(len(nights)) / Decimal(60)
    rounded = average_hours.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
