# 売上の期間集計（U3616）。日付・店・金額の行から、店ごとの今の期間の合計と前の期間の合計、その差を求める純粋な関数。
# 決めた点: 日付は YYYY-MM-DD の文字列のみ受け付け、期間は開始日・終了日の両端を含む。金額は int（bool は拒否）。店は、どちらかの期間に行がある店を対象とし、店名の順に並べる。期間外の行は集計から外すが、日付の形が合わない行は期間に関わらず ValueError にする。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な入力は ValueError で止める。
import re
from datetime import date

# ISO 形式（YYYY-MM-DD）の日付だけを通す。数字は ASCII の 0〜9 に限る。
_ISO_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


# {"責務":"ISO 形式（YYYY-MM-DD）の日付の文字列を date にする",
#  "処理":["文字列であることと、ISO の形（桁数と区切り）であることを確かめる","date.fromisoformat で存在する日付かを確かめる"],
#  "引数":{"text":"日付の文字列","name":"エラー文に使う項目名"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":{"ValueError":"文字列でない、形が違う、存在しない日付の場合"},
#  "副作用":{}}
def _parse_iso_date(text, name):
    if not isinstance(text, str) or not _ISO_DATE.match(text):
        raise ValueError(f"{name} は YYYY-MM-DD の形の文字列で指定してください")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"{name} は存在する日付で指定してください: {text}")


# {"責務":"期間の開始日と終了日を date にし、終了日が開始日より前でないことを確かめる",
#  "処理":["開始日と終了日を ISO 形式として解釈する","終了日が開始日より前なら ValueError にする"],
#  "引数":{"start":"期間の開始日の文字列","end":"期間の終了日の文字列","label":"エラー文に使う期間の名前"},
#  "戻り値":{"tuple":"(開始日, 終了日) の date の組（両端を含む）"},
#  "エラー":{"ValueError":"日付の形が違う、または終了日が開始日より前の場合"},
#  "副作用":{}}
def _parse_period(start, end, label):
    s = _parse_iso_date(start, f"{label}の開始日")
    e = _parse_iso_date(end, f"{label}の終了日")
    if e < s:
        raise ValueError(f"{label}の終了日が開始日より前です")
    return s, e


# {"責務":"期間の引数 (開始日, 終了日) を検査し、date の組にする",
#  "処理":["list か tuple で 2 要素であることを確かめる","_parse_period で日付と順序を確かめる"],
#  "引数":{"period":"(開始日, 終了日) の文字列の組","label":"エラー文に使う期間の名前"},
#  "戻り値":{"tuple":"(開始日, 終了日) の date の組"},
#  "エラー":{"ValueError":"2 要素の列でない、日付の形が違う、終了日が開始日より前の場合"},
#  "副作用":{}}
def _parse_period_arg(period, label):
    if not isinstance(period, (list, tuple)) or len(period) != 2:
        raise ValueError(f"{label}は (開始日, 終了日) の 2 要素で指定してください")
    return _parse_period(period[0], period[1], label)


# {"責務":"金額を検査する（int だけを受け付け、bool と小数は拒否する）",
#  "処理":["bool と int 以外を ValueError で拒否する","int をそのまま返す"],
#  "引数":{"amount":"検査する金額","row":"行の番号（エラー文に使う）"},
#  "戻り値":{"int":"検査を通った金額"},
#  "エラー":{"ValueError":"int 以外、または bool の場合"},
#  "副作用":{}}
def _amount(amount, row):
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise ValueError(f"{row} 番目の金額は整数で指定してください")
    return amount


# {"責務":"店ごとの今の期間と前の期間の売上の合計と、その差を求める",
#  "処理":["期間を (開始日, 終了日) の 2 要素として検査し、date にする","行を (日付, 店, 金額) として検査し、日付を date にする","期間に入る行を、入る期間ごとに店別で合計する（両方の期間に入る行は両方に数える）","どちらかの期間に行がある店を店名の順に並べ、差（今の期間 − 前の期間）を求める"],
#  "引数":{"rows":"(日付, 店, 金額) の行の列（日付は YYYY-MM-DD）","current":"今の期間の (開始日, 終了日)","previous":"前の期間の (開始日, 終了日)"},
#  "戻り値":{"list":"店・current（今の期間の合計）・previous（前の期間の合計）・diff（差）を持つ dict の列"},
#  "エラー":{"ValueError":"行が 3 要素でない、日付の形が違う、店が空の文字列、金額が int でない、期間の終わりが始まりより前の場合"},
#  "副作用":{}}
def sales_period(rows, current, previous):
    cur_s, cur_e = _parse_period_arg(current, "今の期間")
    prev_s, prev_e = _parse_period_arg(previous, "前の期間")
    if not isinstance(rows, (list, tuple)):
        raise ValueError("行は list か tuple の列で指定してください")
    cur_totals = {}
    prev_totals = {}
    for i, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError(f"{i} 番目の行は (日付, 店, 金額) の 3 要素で指定してください")
        day_text, store, amount = row
        day = _parse_iso_date(day_text, f"{i} 番目の日付")
        if not isinstance(store, str) or store == "":
            raise ValueError(f"{i} 番目の店は空でない文字列で指定してください")
        amount = _amount(amount, i)
        # 期間が重なる時は、同じ行を両方の期間に数える
        if cur_s <= day <= cur_e:
            cur_totals[store] = cur_totals.get(store, 0) + amount
        if prev_s <= day <= prev_e:
            prev_totals[store] = prev_totals.get(store, 0) + amount
    out = []
    for store in sorted(set(cur_totals) | set(prev_totals)):
        c = cur_totals.get(store, 0)
        p = prev_totals.get(store, 0)
        out.append({"store": store, "current": c, "previous": p, "diff": c - p})
    return out


