# コンタクトの交換日を求める（U5518）。開封の日付と使用の日数から交換の日付（YYYY-MM-DD）を返す。
# 外部への通信・現在日時の取得・ファイルI/O は行わない。
# 判断: 日数は 1〜365 の整数とし、0 や 366 以上は拒否する（設計書の範囲どおり）。
# {"責務":{"module":"開封の日付と使用の日数から、コンタクトの交換の日付を求める"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を日付にする","_check_days: 日数が bool を除く 1〜365 の整数か確かめる","lens_replace_date: 開封の日付に日数を足し、YYYY-MM-DD で返す"],
#  "補足":"日付の計算は datetime.date を使い、月末や年またぎも正しく扱う。"}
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


# {"責務":{"_check_days":"使用の日数が bool を除く整数で、1〜365 の範囲かを確かめる"},
#  "処理":["bool を除く整数か確かめる","1〜365 の範囲外なら拒否する"],
#  "引数":{"days":"使用の日数"},
#  "戻り値":{"days":"確かめた日数（そのまま返す）"},
#  "エラー":"整数でない、bool、または範囲外の時は ValueError"}
def _check_days(days):
    # bool は int の一種だが、日数としては扱わない
    if isinstance(days, bool) or not isinstance(days, int):
        raise ValueError("使用の日数は整数で指定してください")
    if days < 1 or days > 365:
        raise ValueError("使用の日数は 1 以上 365 以下で指定してください")
    return days


# {"責務":{"lens_replace_date":"開封の日付と使用の日数から、コンタクトの交換の日付を求める"},
#  "処理":["開封の日付を YYYY-MM-DD から日付にする","日数を 1〜365 の整数として確かめる","開封の日付に日数を足す","結果を YYYY-MM-DD の文字列にする"],
#  "引数":{"opened":"開封の日付（YYYY-MM-DD の文字列）","days":"使用の日数（1〜365 の整数）"},
#  "戻り値":{"replace_date":"交換の日付（YYYY-MM-DD の文字列）"},
#  "エラー":"日付の形式が不正、存在しない日付、日数が範囲外または整数でない時は ValueError"}
def lens_replace_date(opened, days):
    # 開封の日付を日付型にする
    opened_date = _parse_date(opened)
    # 日数を範囲内で確かめる
    use_days = _check_days(days)
    # 開封の日付に日数を足して、交換の日付を求める
    replace = opened_date + datetime.timedelta(days=use_days)
    # 表示の形は YYYY-MM-DD の文字列
    return replace.isoformat()
