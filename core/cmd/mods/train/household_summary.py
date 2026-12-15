# 家計の集計（CSV の収支を月と分類で集計し、不備の行を一覧にする）（U3004）
# {"責務":{"module":"CSV 文字列の収支を読み、月ごと・分類ごとの合計と不備の行の一覧を返す"},
#  "処理":["見出しから必要な列の位置を求める","行ごとに日付・金額・区分を確かめ、不備の行は一覧に入れて集計から外す","月ごと・分類ごとに収入と支出を合計し、昇順に並べる"],
#  "引数":{"csv_text":"見出し付きの CSV 文字列"},"戻り値":{"summary":"monthly・by_category・problems を持つ辞書"},
#  "副作用":{},"エラー":{"ValueError":"入力が文字列でない、見出しに必要な列がない、CSV として読めない"}}
import csv
import datetime
import io
import re
from decimal import Decimal, InvalidOperation

# 見出しに必要な列の名前
_REQUIRED_HEADERS = ("日付", "分類", "金額", "区分")
# 日付の形（YYYY-MM-DD）。文字列全体が一致する必要がある
_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# 区分の値（収入か支出の二つだけを認める）
_INCOME = "収入"
_EXPENSE = "支出"


# {"責務":{"_parse_date":"日付の文字列を date に変換し、形が違う・存在しない日付なら None を返す"},
#  "引数":{"text":"前後の空白を除いた日付の文字列"},"戻り値":{"date":"変換できた日付、不正なら None"}}
def _parse_date(text):
    # 形（YYYY-MM-DD）が違えば不正
    if not _DATE_PATTERN.fullmatch(text):
        return None
    try:
        # 2 月 30 日などの存在しない日付も不正にする
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


# {"責務":{"_parse_amount":"金額の文字列を Decimal に変換し、数でなければ None を返す"},
#  "引数":{"text":"金額の文字列"},"戻り値":{"amount":"有限の数の Decimal、数でなければ None"}}
def _parse_amount(text):
    # 前後の空白を除き、空なら不正
    s = text.strip()
    if not s:
        return None
    try:
        value = Decimal(s)
    except InvalidOperation:
        return None
    # NaN・無限大・float に変換できない大きさは数として扱わない
    if not value.is_finite() or not _fits_float(value):
        return None
    return value


# {"責務":{"_fits_float":"Decimal が float として有限の値に変換できるかを確かめる"},
#  "引数":{"value":"確かめる Decimal"},"戻り値":{"ok":"変換できて有限なら True"}}
def _fits_float(value):
    try:
        return float(value) not in (float("inf"), float("-inf"))
    except OverflowError:
        return False


# {"責務":{"_cell":"行から列名の値を取り出し、列が足りなければ空文字を返す"},
#  "引数":{"row":"CSV の一行（文字の列）","position":"列名から列の位置への辞書","name":"取り出す列名"},"戻り値":{"value":"列の値、無ければ空文字"}}
def _cell(row, position, name):
    # 列の位置が行の長さを超えるなら空として扱う
    i = position[name]
    return row[i] if i < len(row) else ""


# {"責務":{"_to_number":"Decimal の合計を出力用の float に変換する"},
#  "引数":{"value":"変換する Decimal"},"戻り値":{"number":"float の値"}}
def _to_number(value):
    return float(value)


# {"責務":{"summarize_household":"CSV の収支を月ごと・分類ごとに合計し、不備の行を行番号つきで返す"},
#  "処理":["入力が文字列か確かめる","CSV を読み、見出しから必要な列の位置を求める","空行を飛ばし、各行の日付・金額・区分を確かめる","不備の行は一覧に入れ、集計には入れない","月ごと・分類ごとに合計し、月と分類を昇順に並べて返す"],
#  "引数":{"csv_text":"見出し（日付, 分類, 金額, 区分）付きの CSV 文字列。区分は収入か支出"},
#  "戻り値":{"summary":"monthly（month, income, expense の列）、by_category（category, total の列）、problems（line, reason の列）を持つ辞書"},
#  "副作用":{},
#  "エラー":{"ValueError":"入力が文字列でない、見出しがない、必要な列がない、CSV の構造が壊れている"},
#  "補足":["金額の合計は 分類ごとの金額の和（区分を問わない）とする","不備の行は一つの理由（最初に見つけたもの）で一覧に入れる","行番号は物理的な行番号（見出しが 1 行目）で、空行も数える"]}
def summarize_household(csv_text):
    # 入力が文字列でなければ拒否する
    if not isinstance(csv_text, str):
        raise ValueError("入力は文字列である必要があります")

    reader = csv.reader(io.StringIO(csv_text, newline=""))
    # 見出し行を読む（BOM と前後の空白を除いて列名にする）
    try:
        header = next(reader, None)
    except csv.Error as exc:
        raise ValueError(f"CSV を読めません: {exc}") from exc
    if header is None:
        raise ValueError("見出しがありません")

    # 列名から位置を引けるようにし、必要な列が揃っているか確かめる
    position = {}
    for i, name in enumerate(header):
        key = name.replace("﻿", "").strip()
        position.setdefault(key, i)
    missing = [h for h in _REQUIRED_HEADERS if h not in position]
    if missing:
        raise ValueError("見出しに必要な列がありません: " + ", ".join(missing))

    # 月ごとの [収入, 支出]、分類ごとの金額の和
    monthly = {}
    by_category = {}
    problems = []

    while True:
        # 次の行の開始行番号（直前の行の最後の物理行の次）
        start_line = reader.line_num + 1
        try:
            row = next(reader)
        except StopIteration:
            break
        except csv.Error as exc:
            raise ValueError(f"CSV を読めません（{start_line} 行目付近）: {exc}") from exc

        # 空行（空白だけの行を含む）は飛ばす
        if all(not cell.strip() for cell in row):
            continue

        # 列が足りない行は、その列の値を空として扱う
        date = _parse_date(_cell(row, position, "日付").strip())
        amount = _parse_amount(_cell(row, position, "金額"))
        kind = _cell(row, position, "区分").strip()
        category = _cell(row, position, "分類").strip()

        # 不備の理由を順に確かめ、最初に見つけた理由で一覧に入れる
        if date is None:
            reason = "日付の形が違います（YYYY-MM-DD）"
        elif amount is None:
            reason = "金額が数ではありません"
        elif kind not in (_INCOME, _EXPENSE):
            reason = "区分が「収入」か「支出」ではありません"
        else:
            reason = None
        if reason is not None:
            problems.append({"line": start_line, "reason": reason})
            continue

        # 月の集計（YYYY-MM）
        month = date.isoformat()[:7]
        totals = monthly.setdefault(month, [Decimal(0), Decimal(0)])
        if kind == _INCOME:
            totals[0] += amount
        else:
            totals[1] += amount

        # 分類の集計（区分を問わず金額を足す）
        by_category[category] = by_category.get(category, Decimal(0)) + amount

    # 月と分類を昇順に並べて出力の形にする
    return {
        "monthly": [
            {"month": m, "income": _to_number(v[0]), "expense": _to_number(v[1])}
            for m, v in sorted(monthly.items())
        ],
        "by_category": [
            {"category": c, "total": _to_number(t)}
            for c, t in sorted(by_category.items())
        ],
        "problems": problems,
    }
