"""水やり・肥料の次の日を求める純粋な関数。

日付は YYYY-MM-DD の文字列で受け取り、現在の日付は取らない。
"""

import datetime
import re

# YYYY-MM-DD の形を表す正規表現（前後の空白や別形式を許さない）
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# YYYY-MM-DD の文字列を date に変換する内部関数
# {
#   "責務": {"_parse_date": "YYYY-MM-DD の文字列を日付にする"},
#   "処理": ["文字列の形を正規表現で確かめる", "実在する日付かを strptime で確かめる"],
#   "引数": {"value": "日付の文字列", "label": "エラー文に出す引数名"},
#   "戻り値": {"date": "変換した datetime.date"},
#   "エラー": {"ValueError": "形が違う、または実在しない日付"},
#   "補足": ["うるう年の 2 月 29 日は、閏年の年だけ受け付ける"]
# }
def _parse_date(value, label):
    # 文字列であること
    if not isinstance(value, str):
        raise ValueError(f"{label} は YYYY-MM-DD の文字列である必要があります")
    # 形を確かめる
    if not _DATE_RE.match(value):
        raise ValueError(f"{label} は YYYY-MM-DD の形である必要があります")
    # 実在する日付かを確かめる
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{label} は実在する日付である必要があります") from exc


# 最後の水やり・施肥の日に間隔の日数を足し、次の日を返す
# {
#   "責務": {"next_watering": "最後の日付と間隔の日数から次の日付を返す"},
#   "処理": ["最後の日付を検査して date にする", "間隔の日数が 1 以上の整数かを確かめる", "間隔を足して次の日付を求める", "YYYY-MM-DD の文字列で返す"],
#   "引数": {"last": "最後の日付（YYYY-MM-DD）", "interval_days": "間隔の日数（1 以上の整数）"},
#   "戻り値": {"next_date": "次の日付（YYYY-MM-DD の文字列）"},
#   "エラー": {"ValueError": "日付の形・実在・間隔の値が不正、または年の範囲を超える"},
#   "補足": ["現在の日付は取らない", "月末・うるう年は datetime の暦計算に従う"]
# }
def next_watering(last, interval_days):
    # 最後の日付を検査する
    last_date = _parse_date(last, "last")

    # 間隔は bool を除く 1 以上の整数に限る
    if isinstance(interval_days, bool) or not isinstance(interval_days, int):
        raise ValueError("interval_days は整数である必要があります")
    if interval_days < 1:
        raise ValueError("interval_days は 1 以上である必要があります")

    # 間隔を足す（9999 年を超える場合は ValueError にする）
    try:
        next_date = last_date + datetime.timedelta(days=interval_days)
    except OverflowError as exc:
        raise ValueError("次の日付が扱える年の範囲を超えます") from exc

    # isoformat は年を四桁に揃えるので、strftime の環境差を避ける
    return next_date.isoformat()
