# 注文の一覧と合計（U3617）。注文の番号・日付・品目・数量の行から、日付と品目ごとの数量の合計と、注文の番号の重複の一覧を求める純粋な関数。
# 決めた点: 行は (注文の番号, 日付, 品目, 数量) の 4 要素。番号と品目は空でない文字列、日付は YYYY-MM-DD（ISO 形式のみ）、数量は int の 1 以上（bool は拒否）。合計は日付順・品目順に並べ、重複は番号ごとに一つだけ、番号順に返す。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な行は ValueError で止める。
import re
from datetime import date

# ISO 形式（YYYY-MM-DD）の日付だけを通す。数字は ASCII の 0〜9 に限る。
_ISO_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


# {"責務":"ISO 形式（YYYY-MM-DD）の日付の文字列を検査し、date にする",
#  "処理":["文字列であることと、ISO の形（桁数と区切り）であることを確かめる","date.fromisoformat で存在する日付かを確かめる"],
#  "引数":{"text":"日付の文字列","row":"行の番号（エラー文に使う）"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、形が違う、存在しない日付の場合"},
#  "副作用":{}}
def _parse_iso_date(text, row):
    if not isinstance(text, str) or not _ISO_DATE.match(text):
        raise ValueError(f"{row} 番目の日付は YYYY-MM-DD の形の文字列で指定してください")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"{row} 番目の日付は存在する日付で指定してください: {text}")


# {"責務":"数量を検査する（int で 1 以上だけを受け付け、bool・小数・0 以下は拒否する）",
#  "処理":["bool と int 以外を ValueError で拒否する","1 より小さい値を ValueError で拒否する"],
#  "引数":{"qty":"検査する数量","row":"行の番号（エラー文に使う）"},
#  "戻り値":{"int":"検査を通った数量"},
#  "エラー":{"ValueError":"int 以外、bool、または 1 より小さい場合"},
#  "副作用":{}}
def _quantity(qty, row):
    if isinstance(qty, bool) or not isinstance(qty, int):
        raise ValueError(f"{row} 番目の数量は整数で指定してください")
    if qty < 1:
        raise ValueError(f"{row} 番目の数量は 1 以上で指定してください")
    return qty


# {"責務":"注文の行から、日付と品目ごとの数量の合計と、注文の番号の重複の一覧を求める",
#  "処理":["rows が list か tuple であることを確かめる","各行を (番号, 日付, 品目, 数量) の 4 要素として検査する","日付と品目の組ごとに数量を合計する","注文の番号の出現回数を数え、2 回以上の番号を番号順に並べる","合計を日付順・品目順に並べる"],
#  "引数":{"rows":"(注文の番号, 日付, 品目, 数量) の行の列"},
#  "戻り値":{"dict":"totals（日付・品目・数量の dict の列、日付順・品目順）と duplicate_orders（重複した注文の番号の list、番号順）"},
#  "エラー":{"ValueError":"rows が列でない、行が 4 要素でない、番号・品目が空の文字列、日付の形が違う、数量が 1 以上の int でない場合"},
#  "副作用":{}}
def order_slip(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("行は list か tuple の列で指定してください")
    totals = {}
    counts = {}
    for i, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != 4:
            raise ValueError(f"{i} 番目の行は (注文の番号, 日付, 品目, 数量) の 4 要素で指定してください")
        order_no, day_text, item, qty = row
        if not isinstance(order_no, str) or order_no == "":
            raise ValueError(f"{i} 番目の注文の番号は空でない文字列で指定してください")
        if not isinstance(item, str) or item == "":
            raise ValueError(f"{i} 番目の品目は空でない文字列で指定してください")
        day = _parse_iso_date(day_text, i)
        qty = _quantity(qty, i)
        key = (day, item)
        totals[key] = totals.get(key, 0) + qty
        counts[order_no] = counts.get(order_no, 0) + 1
    out_totals = [
        {"date": day.isoformat(), "item": item, "qty": qty}
        for (day, item), qty in sorted(totals.items())
    ]
    duplicates = sorted(no for no, n in counts.items() if n > 1)
    return {"totals": out_totals, "duplicate_orders": duplicates}
