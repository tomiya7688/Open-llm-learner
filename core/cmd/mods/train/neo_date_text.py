# 判断: 日付は「YYYY-MM-DD」の str のみ受け付ける。閏年は 4 で割り切れ、100 で割り切れる年は 400 でも割り切れる時だけとする。形式違いや存在しない日付は例外にせず、ok=False と problems で返す。非 str は TypeError とする。
import re


# 内部: 年・月・日の数字だけを取り出す正規表現（全角数字は含めない）
_DATE_PATTERN = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")


# 内部: 閏年かどうかを判定する（4 で割り切れ、かつ 100 で割り切れる年は 400 で割り切れる時だけ閏年）
def _is_leap_year(year: int) -> bool:
    # 西暦の閏年規則をそのまま書く
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


# 内部: 年と月から、その月の日数を返す（2 月は閏年なら 29 日）
def _days_in_month(year: int, month: int) -> int:
    # 2 月だけは閏年の判定が必要になる
    if month == 2:
        return 29 if _is_leap_year(year) else 28
    # 30 日の月は 4・6・9・11 月
    if month in (4, 6, 9, 11):
        return 30
    return 31


# 内部: 年・月・日の組み合わせを検査し、問題の一覧を返す
def _find_problems(year: int, month: int, day: int) -> list:
    problems = []
    # 年は西暦 1 年から扱う（0000 は存在しない年として扱う）
    if year < 1:
        problems.append("年は 1 以上である必要があります")
    # 月が範囲外なら日の検査はできないので、ここで打ち切る
    if not 1 <= month <= 12:
        problems.append("月は 1 から 12 の範囲で指定してください")
        return problems
    # 月の日数を超える日は存在しない
    if not 1 <= day <= _days_in_month(year, month):
        problems.append(f"{year} 年 {month} 月に {day} 日は存在しません")
    return problems


# {"責務": "YYYY-MM-DD の日付文字列を検査し、存在する日付なら「2026年12月17日」の形にする", "処理": "型を確認し、形式が合うか正規表現で見る。年月日が存在するかを閏年も含めて検査し、結果を辞書で返す", "引数": {"value": "日付の文字列（YYYY-MM-DD の str）"}, "戻り値": "存在する日付なら {ok: True, text: 表示文字列}、そうでなければ {ok: False, text: 空文字, problems: 問題の str のリスト}", "エラー": {"TypeError": "value が str でない", "補足": "形式違いや存在しない日付は例外にせず ok=False で返す"}}
def date_text(value: str) -> dict:
    # 型は str のみ許可する
    if not isinstance(value, str):
        raise TypeError("value は str で指定してください")
    # 形式が YYYY-MM-DD と完全に一致するかを確認する
    match = _DATE_PATTERN.fullmatch(value)
    if match is None:
        return {"ok": False, "text": "", "problems": ["形式は YYYY-MM-DD で指定してください: " + value]}
    # 数字の部分を整数にしてから、存在する日付か検査する
    year, month, day = (int(part) for part in match.groups())
    problems = _find_problems(year, month, day)
    if problems:
        return {"ok": False, "text": "", "problems": problems}
    # 表示は月と日を 0 埋めせず、「2026年12月17日」の形にする
    return {"ok": True, "text": f"{year}年{month}月{day}日"}
