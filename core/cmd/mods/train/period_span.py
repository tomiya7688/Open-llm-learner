#!/usr/bin/env python3
# 期間の日数と年月の差（U3604）。開始日と終了日から、日数・年月日の差・和暦の表示文を作る純粋な関数。
# 和暦への変換は wareki.py の to_wareki を使い、標準ライブラリの datetime と re だけを使う。ファイルや外部には触れない。
import datetime
import re

from wareki import to_wareki

# ISO の日付（YYYY-MM-DD）だけを受け付ける形式。
ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":{"parse_iso_date":"YYYY-MM-DD 形式の文字列を datetime.date にする"},
#  "処理":["文字列であることと YYYY-MM-DD の形式を確かめる","datetime.date で暦の上の正しさを確かめる"],
#  "引数":{"text":"日付の文字列（例: 2024-03-01）"},
#  "戻り値":"datetime.date",
#  "副作用":{},
#  "エラー":{"ValueError":"文字列でない、形式が違う、または存在しない日付の時"}}
def parse_iso_date(text):
    # 文字列以外は日付として扱わない。
    if not isinstance(text, str):
        raise ValueError("日付は YYYY-MM-DD の文字列で指定してください")
    if ISO_DATE_PATTERN.match(text) is None:
        raise ValueError(f"日付の形式が違います（YYYY-MM-DD）: {text}")
    year, month, day = (int(part) for part in text.split("-"))
    try:
        return datetime.date(year, month, day)
    except ValueError as error:
        raise ValueError(f"存在しない日付です: {text}") from error


# {"責務":{"_days_in_month":"指定した年月の日数を返す"},
#  "処理":["翌月の 1 日から一日戻して、その月の末日を求める","12 月の時は翌年 1 月を使う"],
#  "引数":{"year":"西暦の年","month":"月（1 から 12）"},
#  "戻り値":"その月の日数（28 から 31）",
#  "副作用":{},
#  "エラー":{}}
def _days_in_month(year, month):
    # 12 月の次は翌年の 1 月になる。
    if month == 12:
        next_first = datetime.date(year + 1, 1, 1)
    else:
        next_first = datetime.date(year, month + 1, 1)
    return (next_first - datetime.timedelta(days=1)).day


# {"責務":{"_add_months":"日付に月数を足す。足した先の月に同じ日が無い時は、その月の末日に丸める"},
#  "処理":["年と月を通し番号にして月数を足し、年と月に戻す","日が月の日数を超えるなら末日にする"],
#  "引数":{"base":"基準の日付（datetime.date）","months":"足す月数（0 以上）"},
#  "戻り値":"datetime.date",
#  "副作用":{},
#  "エラー":{}}
def _add_months(base, months):
    year_shift, month_index = divmod(base.month - 1 + months, 12)
    year = base.year + year_shift
    month = month_index + 1
    day = min(base.day, _days_in_month(year, month))
    return datetime.date(year, month, day)


# {"責務":{"calendar_span":"開始日から終了日までの年・月・日の差を求める（開始日に月数を足した日を基準にし、超えない最大の月数を使う）"},
#  "処理":["年と月の差から月の総数を求める","開始日にその月数を足した日が終了日を超えるなら、月の総数を 1 減らす","基準の日から終了日までの日数を日の差とし、月の総数を 12 で割って年と残りの月に分ける"],
#  "引数":{"start":"開始日（datetime.date）","end":"終了日（datetime.date、開始日以降）"},
#  "戻り値":"(年, 月, 日) の組",
#  "副作用":{},
#  "エラー":{"ValueError":"終了日が開始日より前の時"}}
def calendar_span(start, end):
    if end < start:
        raise ValueError("終了日は開始日以降にしてください")
    months = (end.year - start.year) * 12 + (end.month - start.month)
    # 月末の日（例: 1 月 31 日）は、月の日数が足りない月では末日に丸めて比べる。
    if _add_months(start, months) > end:
        months -= 1
    anchor = _add_months(start, months)
    days = (end - anchor).days
    return (months // 12, months % 12, days)


# {"責務":{"describe_period":"開始日と終了日から、日数・年月日の差・和暦付きの表示文をまとめる"},
#  "処理":["ISO の文字列を日付にする","終了日が開始日より前なら拒否する","日数（差）と年月日の差を求める","開始日と終了日を和暦に変換し、表示文を作る"],
#  "引数":{"start":"開始日（YYYY-MM-DD の文字列）","end":"終了日（YYYY-MM-DD の文字列、開始日以降）"},
#  "戻り値":{"days":"日数（終了日から開始日を引いた差）","years":"年の差","months":"月の差（0 から 11）","remainder_days":"日の差（0 から 30）","start_wareki":"開始日の和暦","end_wareki":"終了日の和暦","text":"表示文（例: 令和6年1月5日から令和6年3月1日まで 56日（0年1か月25日））"},
#  "副作用":{},
#  "エラー":{"ValueError":"日付の形式が不正、存在しない日付、終了日が開始日より前、明治より前、または未来の日付の時（和暦に変換できないため）"}}
def describe_period(start, end):
    start_date = parse_iso_date(start)
    end_date = parse_iso_date(end)
    if end_date < start_date:
        raise ValueError("終了日は開始日以降にしてください")
    days = (end_date - start_date).days
    years, months, remainder_days = calendar_span(start_date, end_date)
    # 和暦への変換は wareki 側で範囲（明治以降・未来でない）を確かめる。
    start_wareki = to_wareki(start_date.year, start_date.month, start_date.day)
    end_wareki = to_wareki(end_date.year, end_date.month, end_date.day)
    text = (
        f"{start_wareki}から{end_wareki}まで {days}日"
        f"（{years}年{months}か月{remainder_days}日）"
    )
    return {
        "days": days,
        "years": years,
        "months": months,
        "remainder_days": remainder_days,
        "start_wareki": start_wareki,
        "end_wareki": end_wareki,
        "text": text,
    }
