# CSV の列の型を推定し、空の値を数える（U3009）。先頭行を見出しとし、各列を整数・小数・日付・文字列のどれかに推定する。
# {"責務":{"module":"CSV の列ごとの型と欠損の数を集計する"},
#  "処理":["入力を検査し、空の行を除いて CSV を読む","列ごとに空でない値と空の値を集める","列ごとに型を推定して返す"],
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"見出しが無い、入力が文字列でない、CSV として読めない、または見出しより列が多い行がある"}}
import csv
import datetime
import io
import re

# 整数の形（符号と ASCII の数字だけ）
INT_PATTERN = re.compile(r"[+-]?[0-9]+")
# 小数の形（指数表記を含む）
DECIMAL_PATTERN = re.compile(r"[+-]?(?:[0-9]+\.[0-9]*|\.[0-9]+|[0-9]+)(?:[eE][+-]?[0-9]+)?")
# 日付の形（YYYY-MM-DD）。実在する日付かは別に確かめる
DATE_PATTERN = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
TYPE_INTEGER = "integer"
TYPE_DECIMAL = "decimal"
TYPE_DATE = "date"
TYPE_TEXT = "text"


# {"責務":{"_is_date":"値が実在する YYYY-MM-DD の日付かを調べる"},
#  "引数":{"value":"空白を除いた値"},"戻り値":{"ok":"日付なら True"},"エラー":[]}
def _is_date(value):
    m = DATE_PATTERN.fullmatch(value)
    if m is None:
        return False
    # 2024-02-30 のような形だけ合う値を、暦の上で拒否する
    try:
        datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return False
    return True


# {"責務":{"_classify":"一つの列の空でない値から型を推定する"},
#  "引数":{"values":"空白を除いた空でない値の列"},"戻り値":{"type":"integer・decimal・date・text のどれか"},"エラー":[]}
def _classify(values):
    # 値が一つも無い列（全部が空）は文字列とする
    if not values:
        return TYPE_TEXT
    # 全部が整数なら整数、整数と小数が混ざるなら小数、全部が日付なら日付とする
    if all(INT_PATTERN.fullmatch(v) for v in values):
        return TYPE_INTEGER
    if all(DECIMAL_PATTERN.fullmatch(v) for v in values):
        return TYPE_DECIMAL
    if all(_is_date(v) for v in values):
        return TYPE_DATE
    return TYPE_TEXT


# CSV の文字列から列ごとの型と欠損の数を集計する（U3009）。
# {"責務":{"profile_csv":"先頭行を見出しとして、列ごとの型と空の値の数を返す"},
#  "処理":["入力が文字列か検査する","BOM を除き、空の行を飛ばして CSV を読む","見出しより列が多い行を拒否する","列ごとに空の値を数え、残りの値から型を推定する"],
#  "引数":{"csv_text":"CSV の文字列（先頭行が見出し）"},
#  "戻り値":{"rows":"データ行の数（見出しを除く）","columns":"列ごとの {name、type、missing}"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"見出しが無い、入力が文字列でない、CSV として読めない、または見出しより列が多い行がある"},
#  "補足":["空の行（改行だけの行）はデータ行に数えない","見出しより列が少ない行は、足りない値を空として扱う","全部が空の列は text とする"]}
def profile_csv(csv_text):
    if not isinstance(csv_text, str):
        raise ValueError("csv_text は文字列にしてください")
    # 先頭の BOM は見出しの一部ではないので除く
    if csv_text.startswith("﻿"):
        csv_text = csv_text[1:]
    try:
        # 改行だけの行は空のリストになるので飛ばす
        rows = [row for row in csv.reader(io.StringIO(csv_text, newline="")) if row]
    except csv.Error as e:
        raise ValueError("CSV として読めません: " + str(e)) from e
    if not rows:
        raise ValueError("見出しの行がありません")
    header = rows[0]
    data = rows[1:]
    width = len(header)
    # 列ごとに、空でない値と空の数を集める
    values = [[] for _ in range(width)]
    missing = [0] * width
    for row_no, row in enumerate(data, start=1):
        if len(row) > width:
            raise ValueError("データ " + str(row_no) + " 行目の列数が見出しより多いです")
        for c in range(width):
            # 足りない列は空として扱う
            value = row[c].strip() if c < len(row) else ""
            if value == "":
                missing[c] += 1
            else:
                values[c].append(value)
    columns = [
        {"name": header[c], "type": _classify(values[c]), "missing": missing[c]}
        for c in range(width)
    ]
    return {"rows": len(data), "columns": columns}
