# 生まれた日からの学年（U4307）。生年月日と基準の日付から、四月二日を境にした学年を求める純粋な関数。
# 日付は YYYY-MM-DD の文字列で受け取り、現在の日付は取らない。不正な日付は ValueError で止める。
import re
from datetime import date

# 日付の書式。YYYY-MM-DD の形だけを受け付ける
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":"YYYY-MM-DD の文字列を datetime.date にする",
#  "処理":["書式が YYYY-MM-DD か確かめる","date として実在する日付か確かめる"],
#  "引数":{"text":"日付の文字列","label":"エラー文に使う項目名"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、書式が違う、実在しない日付の場合"},
#  "副作用":{}}
def _parse_date(text, label):
    if not isinstance(text, str) or _DATE_PATTERN.match(text) is None:
        raise ValueError(f"{label} は YYYY-MM-DD の文字列で指定してください")
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"{label} が実在する日付ではありません: {text}") from exc


# {"責務":"生まれた日から学年を求める。四月二日から翌年の四月一日までの生まれを同じ学年の集まりにする",
#  "処理":["生年月日と基準の日付を検査する","生まれた日が四月二日以降なら生まれ年、それより前なら前の年を、入学の基準の年にする","基準の日付が四月一日以降なら基準の年、それより前なら前の年を、学年度の年にする","学年 = 学年度の年 - (入学の基準の年 + 6) + 1 を返す"],
#  "引数":{"birth":"生年月日（YYYY-MM-DD）","base":"基準の日付（YYYY-MM-DD）"},
#  "戻り値":{"int":"学年。1 以上が在学中の学年。0 以下は就学前（基準の日付の学年度より後に入学する場合）"},
#  "エラー":{"ValueError":"日付の書式が不正、または実在しない日付の場合"},
#  "副作用":{}}
def school_grade(birth, base):
    born = _parse_date(birth, "生年月日")
    today = _parse_date(base, "基準の日付")
    # 生まれた日が四月二日以降なら、その年の四月に入学する学年の集まりに入る
    if (born.month, born.day) >= (4, 2):
        cohort_year = born.year
    else:
        cohort_year = born.year - 1
    # 小学校一年生になる年は、学年の集まりの年から六年後
    entry_year = cohort_year + 6
    # 学年度は四月一日に変わる
    if (today.month, today.day) >= (4, 1):
        school_year = today.year
    else:
        school_year = today.year - 1
    return school_year - entry_year + 1
