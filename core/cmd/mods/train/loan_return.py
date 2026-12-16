#!/usr/bin/env python3
# 貸した物の貸出日と期限の日数と基準の日付から、期限を過ぎた貸出だけを返す純粋な関数。外部接続はしない。
import re
from datetime import date, timedelta

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _parse_date(value, label):
    # {"責務":{"_parse_date":"YYYY-MM-DD 形式の日付文字列を検証して日付オブジェクトにする"},"処理":["文字列型で YYYY-MM-DD の形か確かめる","暦として存在する日付か確かめる"],"引数":{"value":"検証する日付文字列","label":"エラー文に使う項目名"},"戻り値":{"date":"解釈した日付オブジェクト"},"エラー":{"ValueError":"文字列でない・形式が不正・暦として存在しない"},"副作用":{}}
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise ValueError("%sは YYYY-MM-DD 形式の文字列で指定してください: %r" % (label, value))
    try:
        # 暦として存在する日付かどうかを確かめる
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("%sが存在しない日付です: %r" % (label, value))


def overdue_loans(loans, today):
    # {"責務":{"overdue_loans":"貸出の一覧から、基準の日付より後に期限が来る貸出（期限を過ぎた貸出）だけを返す"},"処理":["基準の日付を検証する","各貸出の品名・貸出日・期限の日数を検証する","貸出日に期限の日数を足して期限日を求める","基準の日付が期限日より後なら期限切れとして残す","期限日の早い順（同じなら品名の順）に並べて返す"],"引数":{"loans":"(品名, 貸出日 YYYY-MM-DD, 期限の日数 int) の組の列","today":"基準の日付 YYYY-MM-DD"},"戻り値":{"overdue":"(品名, 期限日 YYYY-MM-DD, 期限から過ぎた日数 int) の一覧"},"エラー":{"ValueError":"品名・日付・期限の日数の形式が不正"},"副作用":{},"補足":["期限日当日はまだ過ぎていないものとして除く","入力の列は変更しない"]}
    # 基準の日付を検証する
    today_date = _parse_date(today, "基準の日付")
    result = []
    for row in loans:
        # 行は (品名, 貸出日, 期限の日数) の 3 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("各行は (品名, 貸出日, 期限の日数) の組で指定してください: %r" % (row,))
        item, lent_text, days = row
        if not isinstance(item, str) or not item:
            raise ValueError("品名は空でない文字列で指定してください: %r" % (item,))
        lent_date = _parse_date(lent_text, "貸出の日付（%s）" % item)
        # 期限の日数は 0 以上の整数（bool は数として扱わない）
        if isinstance(days, bool) or not isinstance(days, int) or days < 0:
            raise ValueError("期限の日数は 0 以上の整数で指定してください（%s）: %r" % (item, days))
        # 貸出日に期限の日数を足して期限日を求める
        due_date = lent_date + timedelta(days=days)
        # 基準の日付が期限日より後なら期限を過ぎている
        if today_date > due_date:
            result.append((item, due_date.isoformat(), (today_date - due_date).days))
    # 期限日の早い順に、同じなら品名の順に並べる
    result.sort(key=lambda entry: (entry[1], entry[0]))
    return result
