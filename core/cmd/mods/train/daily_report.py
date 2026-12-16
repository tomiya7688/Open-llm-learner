#!/usr/bin/env python3
# 作業日報の行（日付と作業時間）を日ごとに合計する純粋な関数。外部接続・ファイル入出力はない。
import math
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


def _check_hours(value):
    # {"責務":{"_check_hours":"作業時間が 0 以上の有限の数であることを検証する"},"処理":["bool を除外する","int または float か確かめる","有限で 0 以上か確かめる"],"引数":{"value":"検証する作業時間"},"戻り値":{"hours":"float にした作業時間"},"エラー":{"ValueError":"数でない・負・無限大・NaN"},"副作用":{}}
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("作業時間は数で指定してください: %r" % (value,))
    # 無限大と NaN は合計できないので拒否する
    if not math.isfinite(value):
        raise ValueError("作業時間は有限の数で指定してください: %r" % (value,))
    if value < 0:
        raise ValueError("作業時間は 0 以上で指定してください: %r" % (value,))
    return float(value)


def daily_totals(rows):
    # {"責務":{"daily_totals":"日付と作業時間の組を日ごとに合計し、日付順の一覧を返す"},"処理":["各行の日付と時間を検証する","日付ごとに時間を集める","日付ごとに合計する","日付の昇順に並べて返す"],"引数":{"rows":"(日付 YYYY-MM-DD, 作業時間) の組の列"},"戻り値":{"totals":"(日付文字列, 合計時間 float) の一覧を日付の昇順にしたもの。行が無ければ空の一覧"},"エラー":{"ValueError":"日付・作業時間の形式が不正"},"副作用":{},"補足":["入力の列は変更しない","同じ日付の行は全て足す"]}
    # 日付ごとに作業時間を集めるための辞書
    grouped = {}
    for row in rows:
        # 行は (日付, 作業時間) の 2 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("各行は (日付, 作業時間) の組で指定してください: %r" % (row,))
        day_text, hours = row
        # 日付を検証し、同じ日付の文字列で集計する
        day = _check_date(day_text)
        grouped.setdefault(day, []).append(_check_hours(hours))
    # 日付の昇順に並べ、日ごとの合計を誤差の少ない方法で求める
    totals = []
    for day in sorted(grouped):
        totals.append((day.isoformat(), math.fsum(grouped[day])))
    return totals
