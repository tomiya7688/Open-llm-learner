"""日付の日本語表記を作る純粋関数を置くモジュール。

設計書 docs/design/user-utilities-18.md の R30 に対応する。
外部へのアクセスや状態の変更は行わない。
"""

# {"責務": "年月日を「2026年12月20日」の日本語表記にする", "処理": "型と範囲を確かめ、閏年を考慮して日数を検査してから文字列を組み立てる", "引数": "year(int, 1以上), month(int, 1〜12), day(int, 1〜その月の日数)", "戻り値": "str（例: 2026年12月20日。月と日は 0 埋めしない）", "エラー": "範囲外は ValueError、型違い（bool を含む）は TypeError", "補足": "閏年は西暦の規則（4で割り切れる年、ただし100で割り切れる年は400で割り切れる年のみ）で判定する"}
def format_date_ja(year, month, day):
    # 型違いを先に弾く。bool は int の部分型なので別に除外する。
    for name, value in (("year", year), ("month", month), ("day", day)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")

    # 年は 1 以上とする。上限は設けない。
    if year < 1:
        raise ValueError("year は 1 以上で指定してください")
    # 月は 1〜12 の範囲に限る。
    if not 1 <= month <= 12:
        raise ValueError("month は 1〜12 で指定してください")

    # その月の日数（閏年の 2 月を含む）を求め、day を検査する。
    last_day = _days_in_month(year, month)
    if not 1 <= day <= last_day:
        raise ValueError(f"day は 1〜{last_day} で指定してください")

    return f"{year}年{month}月{day}日"


# {"責務": "指定の年月の日数を返す", "処理": "月ごとの固定日数を引き、2 月だけ閏年を見て 29 日にする", "引数": "year(int), month(int, 1〜12)", "戻り値": "int（28, 29, 30, 31 のいずれか）", "エラー": "なし（呼び出し側で範囲を確かめてから使う）", "補足": "内部関数。format_date_ja からのみ呼ぶ"}
def _days_in_month(year, month):
    # 2 月は閏年なら 29 日、そうでなければ 28 日。
    if month == 2:
        return 29 if _is_leap_year(year) else 28
    # 4・6・9・11 月は 30 日、それ以外は 31 日。
    if month in (4, 6, 9, 11):
        return 30
    return 31


# {"責務": "西暦の閏年かどうかを判定する", "処理": "4 で割り切れ、100 で割り切れない年、または 400 で割り切れる年を閏年とする", "引数": "year(int)", "戻り値": "bool", "エラー": "なし", "補足": "内部関数。グレゴリオ暦の規則に従う"}
def _is_leap_year(year):
    # 西暦の閏年規則をそのまま書く。
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
