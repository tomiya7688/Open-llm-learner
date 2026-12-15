# 貸し出し品の返却予定日の計算と、返却期限を過ぎた品の一覧を求める純粋な関数。
# 日付は YYYY-MM-DD の文字列で受け取り、ファイルやネットワークには触れない。不正な入力は ValueError で止める。
import datetime
import re

# YYYY-MM-DD の形を確かめる（数字は ASCII の 0〜9 だけ）
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# 貸し出しの項目が持つべき名前
_LOAN_FIELDS = ("item", "lent_on", "days")


# {"責務":"YYYY-MM-DD の文字列を日付にする",
#  "処理":["文字列であり形が YYYY-MM-DD であることを確かめる","datetime.date.fromisoformat で日付にする（存在しない日付は拒否）"],
#  "引数":{"value":"検査する日付の文字列","name":"エラー文に使う項目名"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、形が違う、または存在しない日付の場合"},
#  "副作用":{}}
def _parse_date(value, name):
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise ValueError(f"{name} は YYYY-MM-DD の文字列で指定してください")
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} が存在しない日付です")


# {"責務":"貸し出し日数が 1 以上の整数であることを確かめる",
#  "処理":["bool を拒否する","int でなければ拒否する","1 未満（0・負の数）を拒否する"],
#  "引数":{"days":"貸し出し日数"},
#  "戻り値":{"int":"検査した日数"},
#  "エラー":{"ValueError":"bool・整数でない、または 1 未満の場合"},
#  "副作用":{}}
def _check_days(days):
    # bool は int の一種だが、日数としては扱わない
    if isinstance(days, bool) or not isinstance(days, int):
        raise ValueError("貸し出し日数は整数で指定してください")
    if days < 1:
        raise ValueError("貸し出し日数は 1 以上で指定してください")
    return days


# {"責務":"貸出日から貸し出し日数後の返却予定日を求める",
#  "処理":["貸出日を日付にする","日数を検査する","貸出日に日数を足す（範囲外なら ValueError）","ISO 形式の文字列にする"],
#  "引数":{"lent_on":"貸出日（YYYY-MM-DD）","days":"貸し出し日数（1 以上の整数）"},
#  "戻り値":{"str":"返却予定日（YYYY-MM-DD）"},
#  "エラー":{"ValueError":"貸出日・日数が不正、または返却予定日が日付の範囲を超える場合"},
#  "副作用":{}}
def due_date(lent_on, days):
    lent = _parse_date(lent_on, "貸出日")
    n = _check_days(days)
    try:
        due = lent + datetime.timedelta(days=n)
    except OverflowError:
        raise ValueError("返却予定日が日付の範囲を超えています")
    return due.isoformat()


# {"責務":"返却期限を過ぎている貸し出し品を、返却予定日の早い順に求める",
#  "処理":["今日を日付にする","貸し出しの一覧と各項目（item・lent_on・days）を検査する","各品の返却予定日を求め、今日より前なら対象に入れる","返却予定日の順（同じ日は品名順）に並べる"],
#  "引数":{"loans":"貸し出しの list（item・lent_on（YYYY-MM-DD）・days（1 以上の整数）を持つ dict）","today":"今日の日付（YYYY-MM-DD）"},
#  "戻り値":{"list[dict]":"[{\"item\": 品名, \"due\": 返却予定日}, ...]（返却予定日の早い順）"},
#  "エラー":{"ValueError":"一覧・項目・日付・日数が不正な場合"},
#  "副作用":{}}
def overdue(loans, today):
    today_d = _parse_date(today, "今日")
    if not isinstance(loans, list):
        raise ValueError("貸し出しは list で指定してください")
    found = []
    for loan in loans:
        if not isinstance(loan, dict) or any(field not in loan for field in _LOAN_FIELDS):
            raise ValueError("各貸し出しには item・lent_on・days が必要です")
        item = loan["item"]
        if not isinstance(item, str) or not item.strip():
            raise ValueError("品名は空でない文字列で指定してください")
        due = due_date(loan["lent_on"], loan["days"])
        due_d = datetime.date.fromisoformat(due)
        if due_d < today_d:
            found.append((due_d, item, due))
    found.sort(key=lambda entry: (entry[0], entry[1]))
    return [{"item": item, "due": due} for _, item, due in found]
