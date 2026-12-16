# ペットの体重の増減（U4220）。日付と体重の組の列から、前回との差と増減の符号を付けた行を返す。
# 日付は YYYY-MM-DD の実在する日で、入力の順が昇順（前の日より後）であることを要求する。
# 並べ替えはしない（順序が不正な記録は推測で直さず ValueError にする）。体重は 0 より大きい有限の数に限る。
# {"責務":{"module":"ペットの体重の前回との増減と符号を計算する"},
#  "処理":["_check_date: 日付が YYYY-MM-DD の実在する日か検査する","_check_weight: 体重が 0 より大きい有限の数か検査する","weight_trend: 行を検査し、前回との差と符号を付けて返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
import math


# {"責務":{"_check_date":"日付が YYYY-MM-DD 形式の実在する日かを検査し、date にして返す"},
#  "処理":["文字列かを確かめる","datetime.date.fromisoformat で解析する","解析できない場合は ValueError にする"],
#  "引数":{"value":"検査する日付文字列"},
#  "戻り値":"datetime.date",
#  "エラー":{"ValueError":"文字列でない・形式が違う・実在しない日の場合"}}
def _check_date(value):
    if not isinstance(value, str):
        raise ValueError("日付は文字列（YYYY-MM-DD）で指定してください")
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"日付が正しくありません: {value}")


# {"責務":{"_check_weight":"体重が 0 より大きい有限の数かを検査する"},
#  "処理":["bool を拒否する","int・float 以外を拒否する","inf・nan を拒否する","0 以下を拒否する","float にして返す"],
#  "引数":{"value":"検査する体重","name":"エラー文に出す項目名"},
#  "戻り値":"検査済みの体重（float）",
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _check_weight(value, name):
    # bool は int の一種だが、体重としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    # 体重は正の値に限る
    if value <= 0:
        raise ValueError(f"{name} は 0 より大きい数で指定してください")
    return float(value)


# {"責務":{"weight_trend":"体重の記録の列から、前回との差と増減の符号を付けた行を作る"},
#  "処理":["rows が列か検査する","各行の日付と体重を検査する","日付が前の行より後になっているか確かめる","先頭行は差と符号を None にする","2行目以降は前回との差と符号（+・-・0）を付ける"],
#  "引数":{"rows":"(日付 YYYY-MM-DD, 体重) の列（日付の昇順）"},
#  "戻り値":{"result":"[{date, weight, diff, sign}] の列。diff と sign は先頭行のみ None"},
#  "エラー":{"ValueError":"rows が列でない・行が不正・日付が昇順でない場合"}}
def weight_trend(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は列で指定してください")
    result = []
    prev_date = None
    prev_weight = None
    for i, row in enumerate(rows, start=1):
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            raise ValueError(f"{i} 行目は（日付, 体重）の2要素で指定してください")
        date_text, weight = row
        d = _check_date(date_text)
        w = _check_weight(weight, f"{i} 行目の体重")
        # 日付は昇順に限る。順序が崩れた記録は直さずに拒否する
        if prev_date is not None and d <= prev_date:
            raise ValueError(f"{i} 行目の日付は前の行より後にしてください: {date_text}")
        if prev_date is None:
            # 先頭行は比べる相手が無いので差と符号は持たない
            diff = None
            sign = None
        else:
            diff = w - prev_weight
            if diff > 0:
                sign = "+"
            elif diff < 0:
                sign = "-"
            else:
                sign = "0"
        result.append({"date": date_text, "weight": w, "diff": diff, "sign": sign})
        prev_date = d
        prev_weight = w
    return result
