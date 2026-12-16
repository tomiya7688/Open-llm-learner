#!/usr/bin/env python3
# 名前と誕生日と今日の日付から、今日から一定日数以内に来る誕生日を近い順に並べる純粋な関数。
import re
from datetime import date

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# うるう日の次の出現を探す上限（うるう年は 8 年以内に必ず来る）
_LEAP_SEARCH_YEARS = 8


def _parse_date(value, label):
    # {"責務":{"_parse_date":"YYYY-MM-DD 形式の日付文字列を検証して日付オブジェクトにする"},"処理":["文字列型か確かめる","YYYY-MM-DD の形か確かめる","暦として正しいか確かめる"],"引数":{"value":"検証する日付文字列","label":"エラー文に使う項目名"},"戻り値":{"date":"解釈した日付オブジェクト"},"エラー":{"ValueError":"文字列でない・形式が不正・暦として存在しない"},"副作用":{}}
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError("%sは YYYY-MM-DD 形式の文字列で指定してください: %r" % (label, value))
    try:
        # 暦として存在する日付かどうかを確かめる
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("%sが存在しない日付です: %r" % (label, value))


def _next_occurrence(birthday, today):
    # {"責務":{"_next_occurrence":"誕生日の月日について、今日以降で最も近い出現日を求める"},"処理":["今年の同じ月日があり今日以降ならそれを返す","無ければ翌年以降で同じ月日を探す","うるう日は存在する年だけを候補にする"],"引数":{"birthday":"誕生日（生まれた年は使わない）","today":"今日の日付"},"戻り値":{"next_date":"今日以降で最も近い誕生日の日付"},"エラー":{"ValueError":"上限の年数の中に候補が見つからない（通常は起きない）"},"副作用":{},"補足":["2 月 29 日の誕生日は、存在する次のうるう日に祝う"]}
    # 今年から順に、同じ月日で存在する日付を探す
    for year in range(today.year, today.year + _LEAP_SEARCH_YEARS + 1):
        try:
            # 年を変えた同じ月日が存在するかを確かめる
            candidate = date(year, birthday.month, birthday.day)
        except ValueError:
            # うるう日で、この年が平年なら次の年へ進む
            continue
        if candidate >= today:
            return candidate
    raise ValueError("次の誕生日を求められませんでした: %r" % (birthday,))


def upcoming_birthdays(people, today, within_days):
    # {"責務":{"upcoming_birthdays":"今日から within_days 日以内に来る誕生日を、日数の近い順に返す"},"処理":["今日の日付と日数の上限を検証する","各人の名前と誕生日を検証する","今日以降で最も近い誕生日までの日数を求める","上限以内の人だけを残す","日数の昇順（同じなら名前の順）に並べて返す"],"引数":{"people":"(名前, 誕生日 YYYY-MM-DD) の組の列","today":"今日の日付 YYYY-MM-DD","within_days":"何日以内を対象にするかの 0 以上の整数"},"戻り値":{"birthdays":"(名前, 今日からの日数 int, 次の誕生日 YYYY-MM-DD) の一覧"},"エラー":{"ValueError":"名前・日付・日数の形式が不正"},"副作用":{},"補足":["今日の誕生日は日数 0 として含める","入力の列は変更しない"]}
    # 今日と日数の上限を検証する
    today_date = _parse_date(today, "今日の日付")
    if isinstance(within_days, bool) or not isinstance(within_days, int) or within_days < 0:
        raise ValueError("対象の日数は 0 以上の整数で指定してください: %r" % (within_days,))

    result = []
    for row in people:
        # 行は (名前, 誕生日) の 2 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("各行は (名前, 誕生日) の組で指定してください: %r" % (row,))
        name, birthday_text = row
        if not isinstance(name, str) or not name:
            raise ValueError("名前は空でない文字列で指定してください: %r" % (name,))
        birthday = _parse_date(birthday_text, "誕生日（%s）" % name)
        # 今日から次の誕生日までの日数を求める
        next_date = _next_occurrence(birthday, today_date)
        days_until = (next_date - today_date).days
        # 上限以内の人だけを残す
        if days_until <= within_days:
            result.append((name, days_until, next_date.isoformat()))
    # 日数の近い順に、同じ日数なら名前の順に並べる
    result.sort(key=lambda item: (item[1], item[0]))
    return result
