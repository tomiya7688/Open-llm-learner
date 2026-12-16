# 写真の撮影日順（U4308）。写真の名前と撮影日の組を、撮影日の順に並べ、同じ日付は名前順にする純粋な関数。
# 日付は YYYY-MM-DD の文字列で受け取る。入力の形が不正な時は ValueError で止める。
import re
from datetime import date

# 日付の書式。YYYY-MM-DD の形だけを受け付ける
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":"撮影日の文字列を検査し、実在する日付であることを確かめる",
#  "処理":["文字列であり、書式が YYYY-MM-DD か確かめる","date として実在する日付か確かめる"],
#  "引数":{"text":"撮影日の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、書式が違う、実在しない日付の場合"},
#  "副作用":{}}
def _parse_date(text):
    if not isinstance(text, str) or _DATE_PATTERN.match(text) is None:
        raise ValueError(f"撮影日は YYYY-MM-DD の文字列で指定してください: {text!r}")
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"撮影日が実在する日付ではありません: {text}") from exc


# {"責務":"写真の名前と撮影日の組の一覧を、撮影日の順に並べ、同じ日付は名前順にして返す",
#  "処理":["一覧が list か tuple か確かめる","各要素が（名前, 撮影日）の二つ組で、名前が文字列か確かめる","撮影日を日付にして、（撮影日, 名前）の順に並べる"],
#  "引数":{"photos":"（写真の名前, 撮影日 YYYY-MM-DD）の二つ組の list"},
#  "戻り値":{"list":"（写真の名前, 撮影日）の二つ組を撮影日の順、同日は名前順にした list"},
#  "エラー":{"ValueError":"一覧や要素の形が不正、名前が文字列でない、撮影日が不正な場合"},
#  "副作用":{}}
def order_by_date(photos):
    if not isinstance(photos, (list, tuple)):
        raise ValueError("写真の一覧は list か tuple で指定してください")
    keyed = []
    for item in photos:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("写真は（名前, 撮影日）の二つ組で指定してください")
        name, taken = item
        if not isinstance(name, str):
            raise ValueError("写真の名前は文字列で指定してください")
        # 並べ替えの鍵は日付の値にし、文字列の並びに頼らない
        keyed.append((_parse_date(taken), name, taken))
    # 撮影日の順、同じ日付は名前順に並べる
    keyed.sort(key=lambda entry: (entry[0], entry[1]))
    return [(name, taken) for _, name, taken in keyed]
