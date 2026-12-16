"""血圧・体温などの記録から項目ごとの平均・最高・最低を求める純粋な関数（U4202）。

判断や助言は出さず、数値の要約だけを返す。外部への通信はしない。
"""

import datetime
import decimal
import math

# {
#   "責務": { "vital_summary": "項目ごとの平均・最高・最低を小数第一位で返す" },
#   "処理": [
#     "各行の日付・項目・数値を検証する",
#     "項目ごとに数値を集める",
#     "項目の名前順に平均・最高・最低を計算する",
#     "小数第一位に四捨五入して辞書にする"
#   ],
#   "引数": {
#     "rows": "{date, item, value} の辞書の一覧。dateはYYYY-MM-DD、valueは有限の数値"
#   },
#   "戻り値": {
#     "summary": "項目名をキーに、{mean, max, min}（いずれも小数第一位の数値）を持つ辞書。項目名の昇順"
#   },
#   "エラー": {
#     "ValueError": "キーの欠け・日付の形式不正・数値でない、または有限でない値がある"
#   },
#   "補足": [
#     "rowsが空なら空の辞書を返す",
#     "四捨五入は ROUND_HALF_UP で行う"
#   ]
# }
def vital_summary(rows):
    # 行の一覧の型を確かめる
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は一覧で指定してください")
    # 項目ごとの数値の一覧を作る
    grouped = {}
    for row in rows:
        # 各行の項目と数値を検証する
        item, value = _check_row(row)
        grouped.setdefault(item, []).append(value)
    # 項目名の昇順に要約を作る
    summary = {}
    for item in sorted(grouped):
        values = grouped[item]
        total = sum(values, decimal.Decimal(0))
        mean = total / len(values)
        summary[item] = {
            "mean": _round1(mean),
            "max": _round1(max(values)),
            "min": _round1(min(values)),
        }
    return summary


# {
#   "責務": { "_check_row": "一行の日付・項目・数値を検証して項目と数値を返す" },
#   "処理": [
#     "辞書であることと必要なキーがあることを確かめる",
#     "日付の形式を確かめる",
#     "項目が空でない文字列か確かめる",
#     "数値を有限のDecimalに変換する"
#   ],
#   "引数": { "row": "{date, item, value} の辞書" },
#   "戻り値": { "pair": "（項目名, Decimalの数値）の組" },
#   "エラー": { "ValueError": "形式・型・有限性のどれかが不正" },
#   "補足": ["bool は数値として受け付けない"]
# }
def _check_row(row):
    # 辞書と必要なキーを確かめる
    if not isinstance(row, dict) or not {"date", "item", "value"} <= set(row):
        raise ValueError("rows の各行は date・item・value を持つ辞書で指定してください")
    # 日付は実在するYYYY-MM-DDにする
    date = row["date"]
    if not isinstance(date, str) or len(date) != 10:
        raise ValueError(f"日付は YYYY-MM-DD で指定してください: {date!r}")
    try:
        datetime.date.fromisoformat(date)
    except ValueError as error:
        raise ValueError(f"日付が不正です: {date!r}") from error
    # 項目名は空でない文字列にする
    item = row["item"]
    if not isinstance(item, str) or not item.strip():
        raise ValueError("item は空でない文字列で指定してください")
    # 数値はboolを除き、有限の値にする
    value = row["value"]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"value は数値で指定してください: {value!r}")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"value は有限の数値で指定してください: {value!r}")
    return item, decimal.Decimal(str(value))


# {
#   "責務": { "_round1": "Decimalを小数第一位に四捨五入して数値で返す" },
#   "処理": ["ROUND_HALF_UPで小数第一位に丸める", "floatに変換して返す"],
#   "引数": { "number": "丸める前のDecimal" },
#   "戻り値": { "rounded": "小数第一位に丸めたfloat" },
#   "エラー": {},
#   "補足": []
# }
def _round1(number):
    # 小数第一位に四捨五入する
    return float(number.quantize(decimal.Decimal("0.1"), rounding=decimal.ROUND_HALF_UP))
