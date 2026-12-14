#!/usr/bin/env python3
# 和暦（元号）と西暦の相互変換。明治・大正・昭和・平成・令和に対応し、標準ライブラリの datetime だけを使う。
# {"責務":{"wareki":"西暦の日付と和暦の表記を相互に変換する"},
#  "処理":["元号の表から日付が属する元号と元年からの年数を求める","和暦の表記を元号・年・月・日に分けて西暦に戻す"],
#  "引数":[],"戻り値":[],"副作用":{}}
import datetime

# 元号の表。開始日の新しい順に並べる（新しい元号から順に当てはめるため）。
ERAS = [
    ("令和", datetime.date(2019, 5, 1)),
    ("平成", datetime.date(1989, 1, 8)),
    ("昭和", datetime.date(1926, 12, 25)),
    ("大正", datetime.date(1912, 7, 30)),
    ("明治", datetime.date(1868, 10, 23)),
]

# 元年の表記。年数が 1 の時に「1年」の代わりに使う。
GANNEN = "元"


def _make_date(year, month, day):
    # {"責務":{"_make_date":"年・月・日の整数から暦の上で正しい日付を作る"},"処理":["整数であることを確かめる","datetime.date で暦の上の正しさを確かめる"],"引数":{"year":"西暦の年","month":"月","day":"日"},"戻り値":"datetime.date","副作用":{},"エラー":{"ValueError":"整数でない、または存在しない日付の時"}}
    for value in (year, month, day):
        # 真偽値は整数として扱わない。
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("年・月・日は整数で指定してください")
    try:
        return datetime.date(year, month, day)
    except ValueError as error:
        raise ValueError(f"不正な日付です: {year}-{month}-{day}") from error


def _check_range(day):
    # {"責務":{"_check_range":"日付が 1868-10-23 から今日までの範囲にあることを確かめる"},"処理":["明治の開始日より前を拒否する","今日より後（未来）を拒否する"],"引数":{"day":"確かめる datetime.date"},"戻り値":"なし","副作用":{},"エラー":{"ValueError":"範囲の外の日付の時"}}
    if day < ERAS[-1][1]:
        raise ValueError("1868年10月23日より前は変換できません")
    if day > datetime.date.today():
        raise ValueError("未来の日付は変換できません")


def to_wareki(year, month, day):
    # {"責務":{"to_wareki":"西暦の年月日を和暦の表記（例: 令和8年12月14日）に変換する"},"処理":["日付の正しさと範囲を確かめる","日付が属する元号と開始日を新しい順に探す","元号の開始年からの年数を求め、1 の時は元年と書く"],"引数":{"year":"西暦の年","month":"月（1 から 12）","day":"日"},"戻り値":"和暦の表記の文字列（例: 令和8年12月14日）","副作用":{},"エラー":{"ValueError":"不正な日付、1868年10月23日より前、未来の日付の時"}}
    day_value = _make_date(year, month, day)
    _check_range(day_value)
    # 日付の属する元号を新しい順に探す（開始日以降の最初の元号）。
    for name, start in ERAS:
        if day_value >= start:
            break
    era_year = day_value.year - start.year + 1
    year_text = GANNEN if era_year == 1 else str(era_year)
    return f"{name}{year_text}年{day_value.month}月{day_value.day}日"


def from_wareki(era, year, month, day):
    # {"責務":{"from_wareki":"元号・和暦の年・月・日を西暦の年月日に変換する"},"処理":["元号名が表にあるかを確かめる","元号の年数（「元」は 1）から西暦の年を求める","その日付が元号の期間と今日までの範囲に入るかを確かめる"],"引数":{"era":"元号名（明治・大正・昭和・平成・令和）","year":"元号の年（1 以上の整数、または「元」）","month":"月","day":"日"},"戻り値":"(西暦の年, 月, 日) の組","副作用":{},"エラー":{"ValueError":"未知の元号、年数の不正、不正な日付、元号の期間の外、未来の日付の時"}}
    # 元号の表の位置を探す（ERAS は新しい順）。
    index = None
    for i, (name, _) in enumerate(ERAS):
        if name == era:
            index = i
            break
    if index is None:
        raise ValueError(f"未知の元号です: {era}")
    if year == GANNEN:
        year = 1
    if isinstance(year, bool) or not isinstance(year, int) or year < 1:
        raise ValueError("元号の年は 1 以上の整数（または「元」）で指定してください")

    start = ERAS[index][1]
    # 次の（新しい）元号の開始日があれば、その前日までがこの元号の期間。
    next_start = ERAS[index - 1][1] if index > 0 else None

    gregorian_year = start.year + year - 1
    day_value = _make_date(gregorian_year, month, day)
    if day_value < start or (next_start is not None and day_value >= next_start):
        raise ValueError(f"{era}{year}年は{month}月{day}日の日付がこの元号の期間にありません")
    _check_range(day_value)
    return (day_value.year, day_value.month, day_value.day)
