#!/usr/bin/env python3
# 通帳の入出金の一覧を、月ごとに入金と出金の合計へ分けて集計する純粋な関数。外部通信や保存はしない。
import re
from datetime import date

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
# 通帳の取引の種類として認める値
_KINDS = ("入金", "出金")


def _parse_entry(entry, index):
    # {"責務":{"_parse_entry":"一件の入出金を検証し、年月・種類・金額を取り出す"},"処理":["辞書であることを確かめる","日付が YYYY-MM-DD で暦として正しいか確かめる","種類が入金か出金か確かめる","金額が 0 以上の整数か確かめる"],"引数":{"entry":"一件の入出金の辞書（date・kind・amount を持つ）","index":"エラー文に出す一覧の位置"},"戻り値":{"month":"YYYY-MM 形式の年月","kind":"入金または出金","amount":"金額（円）"},"エラー":{"ValueError":"項目が足りない・形式や値が不正"},"副作用":{}}
    if not isinstance(entry, dict):
        raise ValueError("%d件目は辞書で指定してください" % index)
    date_text = entry.get("date")
    # 日付は文字列で、形式と暦の両方を確かめる
    if not isinstance(date_text, str) or not _DATE_RE.fullmatch(date_text):
        raise ValueError("%d件目の日付は YYYY-MM-DD 形式の文字列で指定してください: %r" % (index, date_text))
    try:
        date.fromisoformat(date_text)
    except ValueError:
        raise ValueError("%d件目の日付が存在しません: %r" % (index, date_text))
    kind = entry.get("kind")
    if kind not in _KINDS:
        raise ValueError("%d件目の種類は 入金 か 出金 で指定してください: %r" % (index, kind))
    amount = entry.get("amount")
    # bool は int の一種なので、金額としては先に弾く
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise ValueError("%d件目の金額は 0 以上の整数の円で指定してください: %r" % (index, amount))
    # 年月は日付の先頭 7 文字（YYYY-MM）
    return date_text[:7], kind, amount


# {"責務":{"monthly_totals":"入出金の一覧を月ごとに入金と出金の合計へ分けて返す"},"処理":["一覧が list であることを確かめる","各件を検証して年月・種類・金額を取り出す","年月ごとに入金と出金の合計へ加算する","年月の昇順に並べて返す"],"引数":{"entries":"入出金の辞書の list（各辞書は date・kind・amount を持つ）"},"戻り値":{"totals":"年月（YYYY-MM）をキーに、{\"入金\": 合計, \"出金\": 合計} を値とする辞書（年月の昇順）"},"エラー":{"ValueError":"一覧が list でない・件の形式や値が不正"},"副作用":{},"補足":["空の一覧は空の辞書を返す","金額の合計は円の整数で、取引のない種類は 0 とする"]}
def monthly_totals(entries):
    # 一覧が list でなければ、件を数えられないので弾く
    if not isinstance(entries, list):
        raise ValueError("入出金は list で指定してください")
    totals = {}
    for index, entry in enumerate(entries, start=1):
        # 一件ずつ検証し、年月・種類・金額を受け取る
        month, kind, amount = _parse_entry(entry, index)
        # 年月ごとの合計を、無ければ 0 から作る
        bucket = totals.setdefault(month, {"入金": 0, "出金": 0})
        bucket[kind] += amount
    # 年月の昇順に並べ直して返す
    return {month: totals[month] for month in sorted(totals)}
