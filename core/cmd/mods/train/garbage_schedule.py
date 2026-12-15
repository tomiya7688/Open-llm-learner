# ごみの収集日を曜日指定から並べる純粋な関数。
# 日付は YYYY-MM-DD の文字列で受け取り、ファイルやネットワークには触れない。不正な入力は ValueError で止める。
import datetime
import re

# YYYY-MM-DD の形を確かめる（数字は ASCII の 0〜9 だけ）
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# 開始日と終了日の差の上限（日）
_MAX_SPAN_DAYS = 366


# {"責務":"YYYY-MM-DD の文字列を日付にする",
#  "処理":["文字列であり形が YYYY-MM-DD であることを確かめる","datetime.date.fromisoformat で日付にする（存在しない日付は拒否）"],
#  "引数":{"value":"検査する日付の文字列","name":"エラー文に使う項目名"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、形が違う、または存在しない日付の場合"},
#  "副作用":{}}
def _parse_date(value, name):
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise ValueError(f"{name} は YYYY-MM-DD の文字列で指定してください")
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} が存在しない日付です")


# {"責務":"曜日の一覧が 0〜6 の整数の重複なしであることを確かめる",
#  "処理":["空でない list であることを確かめる","各要素が bool でない 0〜6 の整数であることを確かめる","重複が無いことを確かめる"],
#  "引数":{"days_of_week":"曜日の一覧（月曜=0、日曜=6）"},
#  "戻り値":{"set":"検査した曜日の集合"},
#  "エラー":{"ValueError":"空、不正な値、または重複がある場合"},
#  "副作用":{}}
def _check_weekdays(days_of_week):
    if not isinstance(days_of_week, list) or not days_of_week:
        raise ValueError("曜日は空でない list で指定してください")
    for day in days_of_week:
        if isinstance(day, bool) or not isinstance(day, int) or not 0 <= day <= 6:
            raise ValueError("曜日は 0（月）〜 6（日）の整数で指定してください")
    if len(set(days_of_week)) != len(days_of_week):
        raise ValueError("曜日が重複しています")
    return set(days_of_week)


# {"責務":"開始日から終了日までの間で、指定の曜日に当たる収集日を並べる",
#  "処理":["開始日・終了日を日付にする","曜日を検査する","終了日が開始日より前、または差が 366 日を超えないか確かめる","開始日から 1 日ずつ進め、曜日が一致する日を ISO 形式で集める"],
#  "引数":{"start":"開始日（YYYY-MM-DD）","days_of_week":"収集する曜日（月曜=0、日曜=6）の list","until":"終了日（YYYY-MM-DD、この日を含む）"},
#  "戻り値":{"list[str]":"収集日（YYYY-MM-DD）の昇順の list"},
#  "エラー":{"ValueError":"日付・曜日が不正、終了日が開始日より前、または差が 366 日を超える場合"},
#  "副作用":{}}
def collection_dates(start, days_of_week, until):
    start_d = _parse_date(start, "開始日")
    until_d = _parse_date(until, "終了日")
    weekdays = _check_weekdays(days_of_week)
    if until_d < start_d:
        raise ValueError("終了日は開始日以降で指定してください")
    if (until_d - start_d).days > _MAX_SPAN_DAYS:
        raise ValueError("開始日と終了日の差は 366 日以内で指定してください")
    result = []
    current = start_d
    while current <= until_d:
        if current.weekday() in weekdays:
            result.append(current.isoformat())
        current += datetime.timedelta(days=1)
    return result
