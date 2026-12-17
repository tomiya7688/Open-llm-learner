# 請求書の支払期日を求める（U5314）。締め日と支払いの月数を引数で受け取り、支払期日（YYYY-MM-DD）を返す。
# 外部への通信・現在日時の取得・保存は行わない（呼び出し側が締め日を渡す）。
# 判断: 締め日は 1〜28 日に限るので、月を足した後も同じ日が必ず存在する（月末の補正は不要）。
# {"責務":{"module":"締め日と支払いの月数から支払期日を求める"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を日付にする","_add_months: 同じ日のまま月数だけ先の日付にする","invoice_due_date: 土曜は翌週の月曜、日曜は翌日の月曜にする"],
#  "補足":"祝日は扱わない。"}
import datetime
import re

_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# 締め日として受け付ける日の範囲
_MIN_CLOSING_DAY = 1
_MAX_CLOSING_DAY = 28
# 支払いの月数の範囲
_MIN_MONTHS = 1
_MAX_MONTHS = 3


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付に変換し、形式や日付が不正なら拒否する"},
#  "処理":["文字列が YYYY-MM-DD の形か確かめる","datetime.date で日付として有効か確かめる"],
#  "引数":{"text":"YYYY-MM-DD の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":"形式が違う、または存在しない日付の時は ValueError"}
def _parse_date(text):
    # 文字列でない値や形式の違う値は、推測せずに拒否する
    if not isinstance(text, str) or not _DATE_PATTERN.match(text):
        raise ValueError("日付は YYYY-MM-DD の文字列で指定してください")
    # 存在しない日付は datetime が ValueError を出す
    return datetime.date.fromisoformat(text)


# {"責務":{"_add_months":"日付を同じ日のまま、指定した月数だけ先の日付にする"},
#  "処理":["月の番号を通し番号にして足す","年と月に戻す"],
#  "引数":{"day":"基準の日付（日は 28 以下）","months":"足す月数（整数）"},
#  "戻り値":{"date":"月数だけ先の日付"},
#  "エラー":"なし（呼び出し側で範囲を検査済みとする）"}
def _add_months(day, months):
    # 1 月を 0 とみなし、通し番号で月を足す
    month_index = day.month - 1 + months
    year = day.year + month_index // 12
    month = month_index % 12 + 1
    return datetime.date(year, month, day.day)


# {"責務":{"invoice_due_date":"締め日と支払いの月数から支払期日を求める"},
#  "処理":["締め日を日付にし、1〜28 日か確かめる","支払いの月数が 1〜3 の整数か確かめる","同じ日の月数先を求める","土曜なら 2 日後、日曜なら 1 日後（月曜）にする"],
#  "引数":{"closing":"締め日（YYYY-MM-DD の文字列・日は 1〜28）","months":"支払いの月数（1〜3 の整数）"},
#  "戻り値":{"due":"支払期日（YYYY-MM-DD の文字列）"},
#  "エラー":"日付の形式が不正、存在しない日付、締め日が 1〜28 日の外、または月数が 1〜3 の外の時は ValueError"}
def invoice_due_date(closing, months):
    closing_date = _parse_date(closing)
    if not (_MIN_CLOSING_DAY <= closing_date.day <= _MAX_CLOSING_DAY):
        raise ValueError("締め日は 1〜28 日の範囲で指定してください")
    # bool は整数として扱わず、拒否する
    if isinstance(months, bool) or not isinstance(months, int):
        raise ValueError("支払いの月数は整数で指定してください")
    if not (_MIN_MONTHS <= months <= _MAX_MONTHS):
        raise ValueError("支払いの月数は 1〜3 の範囲で指定してください")
    due = _add_months(closing_date, months)
    # 土曜（weekday 5）は翌週の月曜、日曜（weekday 6）は翌日の月曜にする
    if due.weekday() == 5:
        due = due + datetime.timedelta(days=2)
    elif due.weekday() == 6:
        due = due + datetime.timedelta(days=1)
    return due.isoformat()


# {"責務":{"invoice_due_label":"支払期日を表示用の文字列にする"},
#  "処理":["支払期日の形式を検査し、「支払期日 YYYY-MM-DD」の形にする"],
#  "引数":{"due":"支払期日（YYYY-MM-DD の文字列）"},
#  "戻り値":{"label":"表示用の文字列（例: 支払期日 2026-02-16）"},
#  "エラー":"日付の形式が不正、または存在しない日付の時は ValueError"}
def invoice_due_label(due):
    return f"支払期日 {_parse_date(due).isoformat()}"
