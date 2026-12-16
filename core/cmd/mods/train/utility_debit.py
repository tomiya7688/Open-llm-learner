# 公共料金の振替日を求める（U4706）。締めの日と振替の日（月の何日か）を引数で受け取り、引き落としの日を辞書で返す。
# 外部への通信・現在日時の取得・保存は行わない（試験を固定するため、締めの日は呼び出し側が渡す）。
# 判断（設計書に無い値を仮に決めた点）:
#   - 「締めの日より後で最初に来る振替日」を引き落とし日とする。締めの日当日は次の月の振替日にする。
#   - 振替の日が月の日数より大きい時（例: 31 日と 2 月）は、その月の末日を振替日とする。
#   - 振替の日は 1〜31 の整数に限る。
# {"責務":{"module":"締めの日と振替の日から、公共料金の引き落とし日と日数を求める"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を日付にする","_debit_in_month: 指定の月の振替日を、月の末日で頭打ちにして求める","utility_debit_date: 締めの日より後で最初の振替日を選び、締めの日からの日数を添えて返す"],
#  "補足":"日数は締めの日から引き落とし日までの暦の日数である。"}
import calendar
import datetime
import re

_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付に変換し、形式や日付が不正なら拒否する"},
#  "処理":["文字列が YYYY-MM-DD の形か確かめる","datetime.date で日付として有効か確かめる"],
#  "引数":{"text":"YYYY-MM-DD の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":"形式が違う、または存在しない日付の時は ValueError"}
def _parse_date(text):
    # 文字列でない値や形式の違う値は、推測せずに拒否する
    if not isinstance(text, str) or not _DATE_PATTERN.match(text):
        raise ValueError("日付は YYYY-MM-DD の文字列で指定してください")
    # 存在しない日付（2 月 30 日など）は datetime が ValueError を出す
    return datetime.date.fromisoformat(text)


# {"責務":{"_debit_in_month":"指定の年と月の振替日を、その月の末日で頭打ちにして求める"},
#  "処理":["その月の日数を求める","振替の日と月の日数の小さい方を日として日付を作る"],
#  "引数":{"year":"年（整数）","month":"月（1〜12 の整数）","debit_day":"振替の日（1〜31 の整数）"},
#  "戻り値":{"date":"その月の振替日"},
#  "エラー":"なし（呼び出し元で検査済みの値を渡す前提）"}
def _debit_in_month(year, month, debit_day):
    # 2 月の 31 日のような存在しない日は、その月の末日にする
    last_day = calendar.monthrange(year, month)[1]
    return datetime.date(year, month, min(debit_day, last_day))


# {"責務":{"utility_debit_date":"締めの日と振替の日から、締めの日より後で最初の引き落とし日を求める"},
#  "処理":["締めの日と振替の日を検査して日付にする","今月の振替日が締めの日より後なら今月を選ぶ","そうでなければ翌月の振替日を選ぶ","締めの日から引き落とし日までの日数を数える"],
#  "引数":{"closing":"締めの日（YYYY-MM-DD の文字列）","debit_day":"振替の日（月の何日か。1〜31 の整数）"},
#  "戻り値":{"引き落とし日":"引き落とし日（YYYY-MM-DD の文字列）","日数":"締めの日から引き落とし日までの日数（整数）"},
#  "エラー":"締めの日の形式が不正、存在しない日付、または振替の日が 1〜31 の整数でない時は ValueError"}
def utility_debit_date(closing, debit_day):
    closing_date = _parse_date(closing)

    # 振替の日は bool を除く整数で、1 から 31 の範囲に限る
    if isinstance(debit_day, bool) or not isinstance(debit_day, int):
        raise ValueError("振替の日は整数で指定してください")
    if not 1 <= debit_day <= 31:
        raise ValueError("振替の日は 1 から 31 の範囲で指定してください")

    # 今月の振替日が締めの日より後なら、それを選ぶ。締めの日当日は次の月にする
    this_month = _debit_in_month(closing_date.year, closing_date.month, debit_day)
    if this_month > closing_date:
        debit = this_month
    else:
        # 翌月へ進める。12 月の次は翌年 1 月になる
        if closing_date.month == 12:
            next_year, next_month = closing_date.year + 1, 1
        else:
            next_year, next_month = closing_date.year, closing_date.month + 1
        debit = _debit_in_month(next_year, next_month, debit_day)

    return {"引き落とし日": debit.isoformat(), "日数": (debit - closing_date).days}
