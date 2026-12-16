# 介護の記録の日別集計（U4310）。日付と項目の記録の一覧から、日ごとに項目の回数を数える純粋な関数。
# 日付は YYYY-MM-DD の文字列で受け取る。入力の形が不正な時は ValueError で止める。
import re
from datetime import date

# 日付の書式。YYYY-MM-DD の形だけを受け付ける
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":"記録の日付の文字列を検査し、実在する日付であることを確かめる",
#  "処理":["文字列であり、書式が YYYY-MM-DD か確かめる","date として実在する日付か確かめる"],
#  "引数":{"text":"記録の日付の文字列"},
#  "戻り値":{"str":"検査が通った日付の文字列（そのまま返す）"},
#  "エラー":{"ValueError":"文字列でない、書式が違う、実在しない日付の場合"},
#  "副作用":{}}
def _check_date(text):
    if not isinstance(text, str) or _DATE_PATTERN.match(text) is None:
        raise ValueError(f"記録の日付は YYYY-MM-DD の文字列で指定してください: {text!r}")
    try:
        date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"記録の日付が実在する日付ではありません: {text}") from exc
    return text


# {"責務":"日付と項目の記録の一覧を日ごとに数え、日付ごとの項目別の回数を返す",
#  "処理":["一覧が list か tuple か確かめる","各要素が（日付, 項目）の二つ組か確かめる","日付を検査し、項目が空でない文字列か確かめる","日付ごとに項目の回数を数える","日付は昇順、項目は名前順に並べて返す"],
#  "引数":{"notes":"（日付 YYYY-MM-DD, 項目の名前）の二つ組の list"},
#  "戻り値":{"dict":"日付（昇順）から、項目名（名前順）と回数の dict への対応"},
#  "エラー":{"ValueError":"一覧や要素の形が不正、日付が不正、項目が空または文字列でない場合"},
#  "副作用":{}}
def care_summary(notes):
    if not isinstance(notes, (list, tuple)):
        raise ValueError("記録の一覧は list か tuple で指定してください")
    counts = {}
    for item in notes:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("記録は（日付, 項目）の二つ組で指定してください")
        day, label = item
        day = _check_date(day)
        if not isinstance(label, str) or label == "":
            raise ValueError("記録の項目は空でない文字列で指定してください")
        per_day = counts.setdefault(day, {})
        per_day[label] = per_day.get(label, 0) + 1
    # 日付は昇順、項目は名前順に並べ直して返す
    return {
        day: {label: per_day[label] for label in sorted(per_day)}
        for day, per_day in sorted(counts.items())
    }
