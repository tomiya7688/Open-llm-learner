"""賞味期限の確認を行う純粋な関数。

品名と期限の組を受け取り、期限切れと期限が近いものを分けて返す。
今日の日付は引数で受け取り、関数の中では取らない。
"""

import datetime
import re

# YYYY-MM-DD の形を表す正規表現
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# YYYY-MM-DD の文字列を date に変換する内部関数
# {
#   "責務": {"_parse_date": "YYYY-MM-DD の文字列を日付にする"},
#   "処理": ["文字列の形を正規表現で確かめる", "実在する日付かを strptime で確かめる"],
#   "引数": {"value": "日付の文字列", "label": "エラー文に出す引数名"},
#   "戻り値": {"date": "変換した datetime.date"},
#   "エラー": {"ValueError": "形が違う、または実在しない日付"},
#   "補足": ["前後の空白や別の区切りの日付は受け付けない"]
# }
def _parse_date(value, label):
    # 文字列であること
    if not isinstance(value, str):
        raise ValueError(f"{label} は YYYY-MM-DD の文字列である必要があります")
    # 形を確かめる
    if not _DATE_RE.match(value):
        raise ValueError(f"{label} は YYYY-MM-DD の形である必要があります")
    # 実在する日付かを確かめる
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{label} は実在する日付である必要があります") from exc


# 品名と期限の一覧を検査し、(品名, 期限の date) の list にする内部関数
# {
#   "責務": {"_validate_items": "品名と期限の組の一覧を検査する"},
#   "処理": ["一覧が list か tuple かを確かめる", "各組が (品名, 期限) の二要素かを確かめる", "品名を空でない文字列として確かめる", "期限を日付として変換する"],
#   "引数": {"items": "(品名, 期限 YYYY-MM-DD) の組の一覧"},
#   "戻り値": {"checked": "(品名, date) の組の list"},
#   "エラー": {"ValueError": "一覧・組・品名・期限が不正"},
#   "補足": ["同じ品名が複数あることは許す（ロットが別の食品があるため）"]
# }
def _validate_items(items):
    # 一覧は list または tuple であること
    if not isinstance(items, (list, tuple)):
        raise ValueError("items は (品名, 期限) の組の一覧である必要があります")

    checked = []
    for item in items:
        # 組は二要素の list または tuple であること
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("items の各要素は (品名, 期限) の組である必要があります")
        name, expiry = item
        # 品名は空でない文字列であること
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("品名は空でない文字列である必要があります")
        checked.append((name, _parse_date(expiry, "期限")))
    return checked


# 期限切れと期限が近い食品を分けて返す
# {
#   "責務": {"expiring_items": "今日の日付を基準に、期限切れと期限が近い食品を分けて返す"},
#   "処理": ["品名と期限を検査する", "今日の日付と within_days を検査する", "期限までの日数を求める", "日数が負なら期限切れ、0 以上 within_days 以下なら期限が近いに分ける", "期限の早い順、同じ期限は品名の順に並べる"],
#   "引数": {"items": "(品名, 期限 YYYY-MM-DD) の組の一覧", "today": "基準の日付（YYYY-MM-DD）", "within_days": "期限が近いとみなす日数（0 以上の整数）"},
#   "戻り値": {"expired": "期限切れの (品名, 期限, 残り日数) の list（残り日数は負）", "soon": "期限が近い (品名, 期限, 残り日数) の list（残り日数は 0 以上 within_days 以下）"},
#   "エラー": {"ValueError": "品名・期限・今日の日付・within_days が不正"},
#   "補足": ["現在の日付は取らない", "期限が within_days より先の食品は、どちらの一覧にも入らない"]
# }
def expiring_items(items, today, within_days):
    # 品名と期限を検査する
    checked = _validate_items(items)

    # 今日の日付を検査する
    today_date = _parse_date(today, "today")

    # within_days は bool を除く 0 以上の整数に限る
    if isinstance(within_days, bool) or not isinstance(within_days, int):
        raise ValueError("within_days は整数である必要があります")
    if within_days < 0:
        raise ValueError("within_days は 0 以上である必要があります")

    expired = []
    soon = []
    for name, expiry_date in checked:
        # 今日から期限までの残り日数
        days_left = (expiry_date - today_date).days
        if days_left < 0:
            expired.append((name, expiry_date.isoformat(), days_left))
        elif days_left <= within_days:
            soon.append((name, expiry_date.isoformat(), days_left))

    # 期限の早い順、同じ期限は品名の順に並べる
    expired.sort(key=lambda row: (row[1], row[0]))
    soon.sort(key=lambda row: (row[1], row[0]))

    return {"expired": expired, "soon": soon}
