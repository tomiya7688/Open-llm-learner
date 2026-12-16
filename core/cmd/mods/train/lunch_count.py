#!/usr/bin/env python3
# 日ごとの人数と欠席の一覧から、給食の数（人数から欠席を引いた数）を求める純粋な関数。
import re
from datetime import date

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _check_date(value):
    # {"責務":{"_check_date":"日付文字列を YYYY-MM-DD 形式として検証し、日付オブジェクトにする"},"処理":["文字列型か確かめる","YYYY-MM-DD の形か確かめる","暦として正しいか確かめる"],"引数":{"value":"検証する日付文字列"},"戻り値":{"date":"解釈した日付オブジェクト"},"エラー":{"ValueError":"文字列でない・形式が不正・暦として存在しない"},"副作用":{}}
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError("日付は YYYY-MM-DD 形式の文字列で指定してください: %r" % (value,))
    try:
        # 暦として存在する日付かどうかを確かめる
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("存在しない日付です: %r" % (value,))


def lunch_count(days, absences):
    # {"責務":{"lunch_count":"日ごとの人数から、その日の欠席者を引いた給食の数を日付順に返す"},"処理":["日ごとの人数を検証して辞書にする","欠席の行を検証し、対象の日の欠席者として数える","日ごとに人数から欠席者数を引く","日付の昇順に並べて返す"],"引数":{"days":"(日付 YYYY-MM-DD, 人数 int) の組の列","absences":"(日付 YYYY-MM-DD, 欠席者の名前) の組の列"},"戻り値":{"counts":"(日付文字列, 給食の数 int) の一覧を日付の昇順にしたもの"},"エラー":{"ValueError":"日付・人数・欠席の形式が不正、同じ日付の重複、欠席の日付が days に無い、欠席者数が人数を超える、同じ日の同じ名前の重複"},"副作用":{},"補足":["欠席者は人数に含まれている前提で引く","入力の列は変更しない"]}
    # 日ごとの人数を辞書にする（同じ日付が二度あれば拒否）
    headcount = {}
    for row in days:
        # 行は (日付, 人数) の 2 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("各行は (日付, 人数) の組で指定してください: %r" % (row,))
        day_text, people = row
        day = _check_date(day_text)
        if isinstance(people, bool) or not isinstance(people, int) or people < 0:
            raise ValueError("人数は 0 以上の整数で指定してください: %r" % (people,))
        if day in headcount:
            raise ValueError("同じ日付が二度指定されています: %s" % day.isoformat())
        headcount[day] = people

    # 欠席者の名前を日ごとに集める（同じ名前の二重計上を防ぐため集合にする）
    absent_names = {}
    for row in absences:
        # 行は (日付, 欠席者の名前) の 2 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("各欠席は (日付, 名前) の組で指定してください: %r" % (row,))
        day_text, name = row
        day = _check_date(day_text)
        if not isinstance(name, str) or not name:
            raise ValueError("欠席者の名前は空でない文字列で指定してください: %r" % (name,))
        if day not in headcount:
            raise ValueError("欠席の日付が人数の一覧にありません: %s" % day.isoformat())
        names = absent_names.setdefault(day, set())
        if name in names:
            raise ValueError("同じ日の同じ欠席者が重複しています: %s %s" % (day.isoformat(), name))
        names.add(name)

    # 日付の昇順に、人数から欠席者数を引いて返す
    counts = []
    for day in sorted(headcount):
        absent = len(absent_names.get(day, ()))
        if absent > headcount[day]:
            raise ValueError("欠席者数が人数を超えています: %s" % day.isoformat())
        counts.append((day.isoformat(), headcount[day] - absent))
    return counts
