# 判断: 週番号は Python 標準の isocalendar() に任せ、表示は「12週」の形にする。
# 日付の書式は YYYY-MM-DD の文字列だけを受け付け、現在の日付は使わない。
# 外部への通信・ファイルI/Oは行わない。
import datetime
import re

# 表示に付ける単位
UNIT = "週"

# 日付の書式（YYYY-MM-DD、数字だけ）
_DATE_PATTERN = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"


# {"責務":{"iso_week_number":"日付が属する ISO 8601 の週番号（月曜始まり）を返す"},
#  "処理":["文字列かつ YYYY-MM-DD の書式かを確かめる","存在する日付かを確かめる","isocalendar() の週番号を取り出す"],
#  "引数":{"date_text":"判定する日付（YYYY-MM-DD の文字列）"},
#  "戻り値":{"week":"ISO 8601 の週番号（整数、1〜53）"},
#  "エラー":"文字列でない、書式が違う、または存在しない日付の時は ValueError",
#  "補足":["一月の第一木曜を含む週が第一週になる（標準の ISO 8601 の定義）","現在の日付は使わないので、同じ入力に対して結果は常に同じ"]}
def iso_week_number(date_text):
    # 文字列で、かつ YYYY-MM-DD の書式かを確かめる
    if not isinstance(date_text, str) or re.fullmatch(_DATE_PATTERN, date_text) is None:
        raise ValueError("日付は YYYY-MM-DD の文字列で指定してください")

    # 存在しない日付（2 月 30 日など）を弾く
    try:
        day = datetime.date.fromisoformat(date_text)
    except ValueError:
        raise ValueError("存在しない日付です: " + date_text)

    # isocalendar() は (年, 週, 曜日) を返すので、週だけ取り出す
    return day.isocalendar()[1]


# {"責務":{"format_week":"週番号を表示用の文字列（例: 12週）にする"},
#  "処理":["週番号を整数として確かめる","単位を付けて文字列にする"],
#  "引数":{"week":"表示する週番号（整数）"},
#  "戻り値":{"text":"表示用の文字列"},
#  "エラー":"整数でない時は ValueError"}
def format_week(week):
    # 整数でない値（小数・文字列など）は表示しない
    if isinstance(week, bool) or not isinstance(week, int):
        raise ValueError("週番号は整数で指定してください")
    return str(week) + UNIT
