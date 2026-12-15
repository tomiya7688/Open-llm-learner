# U3104 締め切りの残り日数（休日を除く営業日）。外部通信はしない。
import datetime
import re


# 日付の形（YYYY-MM-DD）。存在するかは fromisoformat で別に確かめる
_DATE_SHAPE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


# {
#   "責務": {"_parse_date": "YYYY-MM-DD の文字列を存在する日付にする"},
#   "処理": ["文字列かと YYYY-MM-DD の形かを検査する", "datetime.date.fromisoformat で存在する日付かを確かめる"],
#   "引数": {"value": "日付の文字列"},
#   "戻り値": {"date": "datetime.date"},
#   "エラー": {"ValueError": "文字列でない、形が違う、存在しない日付である"}
# }
def _parse_date(value):
    # 形が違う（20261215 や 2026/12/15 など）ものは先に拒否する
    if not isinstance(value, str) or _DATE_SHAPE.fullmatch(value) is None:
        raise ValueError("日付は YYYY-MM-DD の形で指定してください")
    # 形は合っても 2 月 30 日などは存在しないので、ここで拒否する
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError("存在しない日付です")


# {
#   "責務": {"deadline_counts": "今日から締め切りまでの暦日数と営業日数を数える"},
#   "処理": ["今日と締め切りを日付にする", "休日の列かを検査し、休日を日付の集合にする", "同じ日なら両方 0 を返す", "締め切りが後なら（今日, 締め切り] の日を数える", "締め切りが前なら（締め切り, 今日] の日を数え、符号を負にする", "各日について土日（weekday 5, 6）と休日を除いて営業日を数える"],
#   "引数": {"today": "今日の日付（YYYY-MM-DD）", "deadline": "締め切りの日付（YYYY-MM-DD）", "holidays": "休日の列（YYYY-MM-DD）"},
#   "戻り値": {"counts": "{calendar_days, business_days}。締め切りが今日より前なら両方負"},
#   "エラー": {"ValueError": "日付の形が違う、存在しない日付、holidays が列でない"},
#   "補足": ["数える範囲は今日の翌日から締め切りまで（締め切りを含む）", "締め切りが前の場合も、その範囲の日数を同じ規則で数えてから符号を反転する", "休日が土日と重なっても 1 回だけ数える（土日は元から除くため）"]
# }
def deadline_counts(today, deadline, holidays):
    start = _parse_date(today)
    end = _parse_date(deadline)
    # 休日は列で受け取る必要がある
    if not isinstance(holidays, (list, tuple)):
        raise ValueError("休日は列で指定してください")
    holiday_set = {_parse_date(day) for day in holidays}
    # 同じ日なら残り日数は 0
    if end == start:
        return {"calendar_days": 0, "business_days": 0}
    one_day = datetime.timedelta(days=1)
    # 数える範囲と符号を決める（締め切りが前なら範囲を反転して符号を負にする）
    if end > start:
        first = start + one_day
        last = end
        sign = 1
    else:
        first = end + one_day
        last = start
        sign = -1
    calendar_days = (last - first).days + 1
    business_days = 0
    day = first
    while day <= last:
        # 土曜（5）と日曜（6）、休日を除いて営業日を数える
        if day.weekday() < 5 and day not in holiday_set:
            business_days += 1
        day += one_day
    return {
        "calendar_days": sign * calendar_days,
        "business_days": sign * business_days,
    }
