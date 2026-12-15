# 支払い期限の一覧を「期限切れ・今週・来月・それ以降」に分ける純粋な関数。
# 今日の日付は呼び出し側が渡す。ファイルやネットワークには触れず、不正な入力は ValueError で止める。
import datetime
import re

# YYYY-MM-DD の形を確かめる（数字は ASCII の 0〜9 だけ）
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# 「今週」は今日を含む先の日数（今日から 7 日間）
_WEEK_DAYS = 7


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


# {"責務":"項目の一覧が name と due を持ち、名前が空でなく重複しないことを確かめる",
#  "処理":["各項目が dict で name と due を持つことを確かめる","name が空でない文字列で、重複していないことを確かめる","due を日付にする"],
#  "引数":{"items":"項目の list（name・due を持つ dict）"},
#  "戻り値":{"list[tuple]":"(期限の日付, 名前) の list（入力の順）"},
#  "エラー":{"ValueError":"項目・名前・期限が不正、または名前が重複する場合"},
#  "副作用":{}}
def _check_items(items):
    if not isinstance(items, list):
        raise ValueError("項目は list で指定してください")
    seen = set()
    parsed = []
    for item in items:
        if not isinstance(item, dict) or "name" not in item or "due" not in item:
            raise ValueError("各項目には name と due が必要です")
        name = item["name"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name は空でない文字列で指定してください")
        if name in seen:
            raise ValueError(f"名前が重複しています: {name}")
        seen.add(name)
        parsed.append((_parse_date(item["due"], "支払期限"), name))
    return parsed


# {"責務":"今日の日付と次の月（年・月）を返す",
#  "処理":["今日の 7 日後を求める（範囲外なら最大日付にする）","翌月の年と月を求める（12 月の翌月は翌年 1 月）"],
#  "引数":{"today":"今日の日付"},
#  "戻り値":{"tuple":"(今週の終わりの日付, 翌月の (年, 月))"},
#  "エラー":{},
#  "副作用":{}}
def _week_end_and_next_month(today):
    try:
        week_end = today + datetime.timedelta(days=_WEEK_DAYS - 1)
    except OverflowError:
        week_end = datetime.date.max
    year, month = today.year, today.month + 1
    if month == 13:
        year, month = year + 1, 1
    return week_end, (year, month)


# {"責務":"支払い項目を期限の状態ごとに名前の一覧にする",
#  "処理":["今日と項目を検査する","期限の早い順（同じ日は名前順）に並べる","期限が今日より前なら overdue、今日から 7 日以内なら this_week、来月なら next_month、それ以外は later に入れる"],
#  "引数":{"items":"項目の list（name・due（YYYY-MM-DD）を持つ dict）","today":"今日の日付（YYYY-MM-DD）"},
#  "戻り値":{"dict":"{\"overdue\": [...], \"this_week\": [...], \"next_month\": [...], \"later\": [...]}（各 list は期限順の名前）"},
#  "エラー":{"ValueError":"項目・日付が不正、または名前が重複する場合"},
#  "副作用":{}}
def due_summary(items, today):
    today_d = _parse_date(today, "今日")
    parsed = sorted(_check_items(items))
    week_end, next_key = _week_end_and_next_month(today_d)
    result = {"overdue": [], "this_week": [], "next_month": [], "later": []}
    for due, name in parsed:
        if due < today_d:
            key = "overdue"
        elif due <= week_end:
            key = "this_week"
        elif (due.year, due.month) == next_key:
            key = "next_month"
        else:
            key = "later"
        result[key].append(name)
    return result
