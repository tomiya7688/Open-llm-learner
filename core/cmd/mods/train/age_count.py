# 満年齢と数え年を求める（U4401）。生年月日と基準の日を引数で受け取り、結果を辞書で返す。
# 外部への通信・現在日時の取得・保存は行わない（試験を固定するため、基準の日は呼び出し側が渡す）。
# {"責務":{"module":"生年月日と基準の日から満年齢と数え年を求める"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を日付にする","age_kazoe: 基準日が生年月日より前なら拒否し、満年齢と数え年を求める"],
#  "補足":"満年齢は誕生日を迎えた時に一つ増える。数え年は生まれた年を一歳とし、年が変わると一つ増える。"}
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


# {"責務":{"age_kazoe":"生年月日と基準の日から満年齢と数え年を求める"},
#  "処理":["生年月日と基準日を日付にする","基準日が生年月日より前なら拒否する","満年齢は年の差から、誕生日がまだなら一つ引く","数え年は年の差に一を足す"],
#  "引数":{"birth":"生年月日（YYYY-MM-DD の文字列）","today":"基準の日（YYYY-MM-DD の文字列）"},
#  "戻り値":{"満年齢":"満年齢（整数）","数え年":"数え年（整数）"},
#  "エラー":"日付の形式が不正、存在しない日付、または基準日が生年月日より前の時は ValueError"}
def age_kazoe(birth, today):
    birth_date = _parse_date(birth)
    today_date = _parse_date(today)
    if today_date < birth_date:
        raise ValueError("基準の日は生年月日より前にできません")

    # 年の差を取り、誕生日（月と日）がまだ来ていなければ満年齢は一つ少ない
    years = today_date.year - birth_date.year
    birthday_reached = (today_date.month, today_date.day) >= (birth_date.month, birth_date.day)
    full_age = years if birthday_reached else years - 1

    # 数え年は生まれた年を一歳とし、年が変わるごとに一つ増える
    kazoe = years + 1

    return {"満年齢": full_age, "数え年": kazoe}
