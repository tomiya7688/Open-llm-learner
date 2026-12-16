# 郵送の締切日の逆算（U4409）。到着希望日と郵送にかかる日数から、投函の最終日（YYYY-MM-DD）を求める純粋な関数。
# 日数は暦の日で数え、休日は考えない。外部には接続せず、標準ライブラリだけを使う。
import datetime
import re

# 日付の書式。YYYY-MM-DD の十進数字だけを受け付ける。
_DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


# {"責務":"YYYY-MM-DD の文字列を日付にする",
#  "処理":["文字列であることを確かめる","書式を正規表現で確かめる","暦として正しいかを date.fromisoformat で確かめる"],
#  "引数":{"name":"項目名（エラー文に使う）","text":"YYYY-MM-DD の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、書式が正しくない、または暦として存在しない場合"},
#  "副作用":{}}
def _parse_date(name, text):
    if not isinstance(text, str) or _DATE_PATTERN.match(text) is None:
        raise ValueError(f"{name} {text!r} は YYYY-MM-DD の文字列で指定してください")
    try:
        return datetime.date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"{name} {text!r} は存在する日付で指定してください") from exc


# {"責務":"到着希望日から郵送の日数だけさかのぼった、投函の最終日を求める",
#  "処理":["到着希望日を日付にする","日数が 0 以上の整数（bool を除く）であることを確かめる","到着希望日から日数の日数を引く","結果を YYYY-MM-DD にする"],
#  "引数":{"arrival":"到着希望日（YYYY-MM-DD）","days":"郵送にかかる日数（暦の日、0 以上の整数）"},
#  "戻り値":{"str":"投函の最終日（YYYY-MM-DD）"},
#  "エラー":{"ValueError":"日付が不正、日数が整数でない・負の数、または計算が範囲を超える場合"},
#  "副作用":{},
#  "補足":"休日は考えない。日数が 0 なら到着希望日そのものを返す"}
def latest_mail_date(arrival, days):
    arrival_date = _parse_date("到着希望日", arrival)
    if isinstance(days, bool) or not isinstance(days, int) or days < 0:
        raise ValueError(f"郵送の日数 {days!r} は 0 以上の整数で指定してください")
    try:
        latest = arrival_date - datetime.timedelta(days=days)
    except OverflowError as exc:
        raise ValueError("計算の結果が日付の範囲を超えています") from exc
    return latest.isoformat()
