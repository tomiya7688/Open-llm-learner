# 気温の換算と日次集計を行う補助関数（標準ライブラリのみ、計算は Decimal で行う）。
# 作者: Tomiya
import datetime
import math
import re
from decimal import Decimal, ROUND_HALF_UP

# 結果を小数第1位に丸める単位
_ONE_DECIMAL = Decimal("0.1")
# 日付の形式 YYYY-MM-DD（暦として正しいかは strptime で別途確認する）
_DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")


# {
#   "責務": { "_to_decimal": "数値を有限の Decimal に変換し、数値でない値を拒否する" },
#   "処理": [
#     "bool を数値として拒否する",
#     "Decimal と int はそのまま Decimal にする",
#     "float は有限かを確認してから repr 経由で変換し、2進数の誤差を持ち込まない",
#     "NaN と無限大を拒否する"
#   ],
#   "引数": {
#     "value": "変換する値",
#     "name": "エラーメッセージに出す項目名"
#   },
#   "戻り値": { "result": "有限の Decimal" },
#   "エラー": { "ValueError": "数値でない、bool、NaN、無限大のいずれかの場合" }
# }
def _to_decimal(value, name):
    # bool は int の下位型だが、気温の値としては不正なので先に拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} は数値で指定してください")
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, float):
        # 無限大や NaN は Decimal にしても意味がないので先に拒否する
        if not math.isfinite(value):
            raise ValueError(f"{name} は有限の数値で指定してください")
        # repr は最短の10進表記を返すため、0.1 などを正確に扱える
        result = Decimal(repr(value))
    else:
        raise ValueError(f"{name} は数値で指定してください")
    if not result.is_finite():
        raise ValueError(f"{name} は有限の数値で指定してください")
    return result


# {
#   "責務": { "_round_one_decimal": "Decimal を小数第1位に四捨五入（ROUND_HALF_UP）して float にする" },
#   "処理": ["小数第1位に ROUND_HALF_UP で丸める", "表示と比較しやすい float に変換する"],
#   "引数": { "value": "丸める Decimal" },
#   "戻り値": { "result": "小数第1位に丸めた float" }
# }
def _round_one_decimal(value):
    # 0.5 の位は絶対値が大きい方へ丸める（銀行丸めにしない）
    return float(value.quantize(_ONE_DECIMAL, rounding=ROUND_HALF_UP))


# {
#   "責務": { "to_celsius": "華氏の気温を摂氏に換算し、小数第1位に丸める" },
#   "処理": ["値を Decimal に変換する", "(F - 32) * 5 / 9 で換算する", "小数第1位に ROUND_HALF_UP で丸める"],
#   "引数": { "f": "華氏の気温（数値）" },
#   "戻り値": { "result": "摂氏の気温（小数第1位に丸めた float）" },
#   "エラー": { "ValueError": "数値でない、bool、NaN、無限大の場合" }
# }
def to_celsius(f):
    # 入力を Decimal にして誤差を抑える
    value = _to_decimal(f, "f")
    # 換算式: C = (F - 32) * 5 / 9
    celsius = (value - Decimal(32)) * Decimal(5) / Decimal(9)
    return _round_one_decimal(celsius)


# {
#   "責務": { "to_fahrenheit": "摂氏の気温を華氏に換算し、小数第1位に丸める" },
#   "処理": ["値を Decimal に変換する", "C * 9 / 5 + 32 で換算する", "小数第1位に ROUND_HALF_UP で丸める"],
#   "引数": { "c": "摂氏の気温（数値）" },
#   "戻り値": { "result": "華氏の気温（小数第1位に丸めた float）" },
#   "エラー": { "ValueError": "数値でない、bool、NaN、無限大の場合" }
# }
def to_fahrenheit(c):
    # 入力を Decimal にして誤差を抑える
    value = _to_decimal(c, "c")
    # 換算式: F = C * 9 / 5 + 32
    fahrenheit = value * Decimal(9) / Decimal(5) + Decimal(32)
    return _round_one_decimal(fahrenheit)


# {
#   "責務": { "_parse_record": "日次レコード1件を検査し、日付と気温を取り出す" },
#   "処理": [
#     "辞書であり、date・min_c・max_c があるかを確認する",
#     "date が YYYY-MM-DD の実在する日付かを確認する",
#     "min_c と max_c を有限の Decimal にする",
#     "min_c が max_c を超えていないかを確認する"
#   ],
#   "引数": {
#     "index": "エラーメッセージに出す入力の位置（0始まり）",
#     "record": "検査する日次レコード"
#   },
#   "戻り値": {
#     "date": "検査済みの日付文字列",
#     "min_c": "最低気温の Decimal",
#     "max_c": "最高気温の Decimal"
#   },
#   "エラー": { "ValueError": "辞書でない、キー不足、日付形式不正、数値不正、min_c > max_c のいずれかの場合" }
# }
def _parse_record(index, record):
    # 辞書以外は項目を取り出せないので先に拒否する
    if not isinstance(record, dict):
        raise ValueError(f"records[{index}] は辞書で指定してください")
    for key in ("date", "min_c", "max_c"):
        if key not in record:
            raise ValueError(f"records[{index}] に {key} がありません")

    date_text = record["date"]
    # 形式が YYYY-MM-DD で、暦上も存在する日付かを確認する
    if not isinstance(date_text, str) or not _DATE_PATTERN.fullmatch(date_text):
        raise ValueError(f"records[{index}] の date は YYYY-MM-DD 形式で指定してください")
    try:
        datetime.datetime.strptime(date_text, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"records[{index}] の date は実在する日付で指定してください")

    min_c = _to_decimal(record["min_c"], f"records[{index}] の min_c")
    max_c = _to_decimal(record["max_c"], f"records[{index}] の max_c")
    # 最低気温が最高気温を上回るデータは誤りとして拒否する
    if min_c > max_c:
        raise ValueError(f"records[{index}] は min_c が max_c を超えています")
    return date_text, min_c, max_c


# {
#   "責務": { "summarize_daily": "日次の気温レコードを集計し、最高・最低・平均・猛暑日数と表示文を返す" },
#   "処理": [
#     "records が1件以上のリストかを確認する",
#     "threshold_c を Decimal にする",
#     "各レコードを検査する（入力の順で処理し、日付順には並べ替えない）",
#     "各日の平均を (min_c + max_c) / 2 で求める",
#     "最高気温・最低気温が最も高い・低い日を、同値なら入力の先頭で選ぶ",
#     "各日の平均の平均を求め、小数第1位に丸める",
#     "max_c が threshold_c 以上の日数を数える",
#     "日本語の1行表示を作る"
#   ],
#   "引数": {
#     "records": "[{\"date\": \"YYYY-MM-DD\", \"min_c\": 数値, \"max_c\": 数値}] のリスト",
#     "threshold_c": "猛暑日とみなす最高気温（摂氏）の下限"
#   },
#   "戻り値": {
#     "days": "集計した日数",
#     "highest": "{\"date\", \"temp_c\"}：最高気温とその日付",
#     "lowest": "{\"date\", \"temp_c\"}：最低気温とその日付",
#     "mean": "各日の平均の平均（小数第1位に丸めた float）",
#     "hot_days": "max_c が threshold_c 以上の日数",
#     "display": "日本語の1行表示"
#   },
#   "エラー": { "ValueError": "records が空・リスト以外、各レコードや threshold_c が不正な場合" }
# }
def summarize_daily(records, threshold_c):
    # 空のリストは集計できないので拒否する
    if not isinstance(records, list) or len(records) == 0:
        raise ValueError("records は1件以上のリストで指定してください")
    threshold = _to_decimal(threshold_c, "threshold_c")

    # 入力の順を保ったまま全件を検査する
    parsed = [_parse_record(i, record) for i, record in enumerate(records)]

    # 各日の平均は (最低 + 最高) / 2
    day_means = [(min_c + max_c) / Decimal(2) for _, min_c, max_c in parsed]
    mean = _round_one_decimal(sum(day_means, Decimal(0)) / Decimal(len(day_means)))

    # 最高・最低は厳密な大小比較で更新し、同値なら先に現れた日を採用する
    hi_date, hi_val = parsed[0][0], parsed[0][2]
    lo_date, lo_val = parsed[0][0], parsed[0][1]
    for date_text, min_c, max_c in parsed[1:]:
        if max_c > hi_val:
            hi_date, hi_val = date_text, max_c
        if min_c < lo_val:
            lo_date, lo_val = date_text, min_c

    # 猛暑日は最高気温が閾値以上の日（閾値ちょうども含む）
    hot_days = sum(1 for _, _, max_c in parsed if max_c >= threshold)

    days = len(parsed)
    display = (
        f"{days}日間: 最高 {float(hi_val):.1f}℃（{hi_date}）、"
        f"最低 {float(lo_val):.1f}℃（{lo_date}）、"
        f"平均 {mean:.1f}℃、"
        f"{float(threshold):.1f}℃以上 {hot_days}日"
    )
    return {
        "days": days,
        "highest": {"date": hi_date, "temp_c": float(hi_val)},
        "lowest": {"date": lo_date, "temp_c": float(lo_val)},
        "mean": mean,
        "hot_days": hot_days,
        "display": display,
    }
