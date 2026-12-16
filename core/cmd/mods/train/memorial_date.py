# 法事の日取り（U4309）。亡くなった日と年数から、その年数後の同じ月日を求める純粋な関数。
# 二月二十九日は、該当年が閏年でなければ二月二十八日にする。入力が不正な時は ValueError で止める。
import re
from datetime import date

# 日付の書式。YYYY-MM-DD の形だけを受け付ける
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":"亡くなった日の文字列を検査し、実在する日付であることを確かめる",
#  "処理":["文字列であり、書式が YYYY-MM-DD か確かめる","date として実在する日付か確かめる"],
#  "引数":{"text":"亡くなった日の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、書式が違う、実在しない日付の場合"},
#  "副作用":{}}
def _parse_date(text):
    if not isinstance(text, str) or _DATE_PATTERN.match(text) is None:
        raise ValueError(f"亡くなった日は YYYY-MM-DD の文字列で指定してください: {text!r}")
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"亡くなった日が実在する日付ではありません: {text}") from exc


# {"責務":"亡くなった日から年数の後の同じ月日を求め、YYYY-MM-DD の文字列で返す",
#  "処理":["亡くなった日を検査する","年数が 1 以上の整数か確かめる（真偽値は不可）","年を年数だけ進める","二月二十九日で、進めた年が閏年でなければ二月二十八日にする"],
#  "引数":{"died":"亡くなった日（YYYY-MM-DD）","years":"年数（1 以上の整数）"},
#  "戻り値":{"str":"法事の日取り（YYYY-MM-DD）"},
#  "エラー":{"ValueError":"日付が不正、年数が整数でない、または 1 未満の場合"},
#  "副作用":{}}
def next_memorial(died, years):
    base = _parse_date(died)
    # bool は int の一種なので、型まで確かめて除く
    if isinstance(years, bool) or not isinstance(years, int) or years < 1:
        raise ValueError(f"年数は 1 以上の整数で指定してください: {years!r}")
    target_year = base.year + years
    # 二月二十九日の法事は、閏年でない年なら二月二十八日にする
    if base.month == 2 and base.day == 29:
        try:
            return date(target_year, 2, 29).isoformat()
        except ValueError:
            return date(target_year, 2, 28).isoformat()
    return date(target_year, base.month, base.day).isoformat()
