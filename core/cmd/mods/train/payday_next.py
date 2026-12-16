#!/usr/bin/env python3
# 次の受取日を求める純粋な関数。外部への通信はしない。
# {"責務":{"payday_next":"基準の日以降で最初に来る受取日を求める"},
#  "処理":["基準の日・周期・受取日の入力を検査する","基準の月から周期の月数ごとに受取日の候補を作る","基準の日以降で最初の候補を返す"],
#  "引数":{"base_date":"基準の日（YYYY-MM-DD）","period_months":"受取の周期（月数、一以上の整数）","payday_day":"受取日（日、一から二十八の整数）"},
#  "戻り値":{"next_payday":"基準の日以降の最初の受取日（YYYY-MM-DD）"},"副作用":{},
#  "エラー":{"ValueError":"日付の形式が不正、周期・受取日が範囲外、または型が違う"},
#  "補足":["受取日を二十八日までに限り、月末の扱いを推測しない","周期は基準の日の月を起点に数える"]}
import datetime
import re

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _parse_base_date(text):
    # {"責務":{"_parse_base_date":"YYYY-MM-DD の文字列を日付にする"},"処理":["形式を正規表現で確かめる","日付として解釈する"],"引数":{"text":"基準の日の文字列"},"戻り値":{"date":"日付"},"副作用":{},"エラー":{"ValueError":"形式または日付が不正"}}
    if not isinstance(text, str) or not _DATE_RE.match(text):
        raise ValueError("base_date は YYYY-MM-DD で指定してください")
    try:
        # 存在しない日（二月三十日など）はここで弾く
        return datetime.date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError("base_date が存在しない日付です") from exc


def _is_int(value):
    # {"責務":{"_is_int":"真偽値を除いた整数かどうかを判定する"},"処理":["真偽値を除外する","整数かを判定する"],"引数":{"value":"調べる値"},"戻り値":{"ok":"整数なら真"},"副作用":{},"エラー":{}}
    return isinstance(value, int) and not isinstance(value, bool)


def next_payday(base_date, period_months, payday_day):
    # {"責務":{"next_payday":"基準の日以降で最初に来る受取日を求める"},
    #  "処理":["基準の日を解釈する","周期と受取日を検査する","k を 0 から増やし、基準の月から k 周期後の受取日の候補を作る","基準の日以上の最初の候補を返す"],
    #  "引数":{"base_date":"基準の日（YYYY-MM-DD）","period_months":"周期の月数","payday_day":"受取日（日）"},
    #  "戻り値":{"next_payday":"受取日（YYYY-MM-DD）"},"副作用":{},"エラー":{"ValueError":"入力が不正"}}
    base = _parse_base_date(base_date)
    if not _is_int(period_months) or period_months < 1:
        raise ValueError("period_months は一以上の整数で指定してください")
    if not _is_int(payday_day) or not 1 <= payday_day <= 28:
        raise ValueError("payday_day は一から二十八の整数で指定してください")
    # 基準の月を通し番号にする（年 × 12 + 月の 0 始まり）
    base_index = base.year * 12 + (base.month - 1)
    k = 0
    while True:
        # 周期 k 回後の月の受取日の候補
        index = base_index + k * period_months
        year, month0 = divmod(index, 12)
        candidate = datetime.date(year, month0 + 1, payday_day)
        if candidate >= base:
            return candidate.isoformat()
        k += 1
