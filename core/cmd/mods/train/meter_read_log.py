# 検針の使用量（U4213）。日付と検針値の組を古い順に入れ、前回との差を使用量にする。
# 検針値が前回より小さい場合（巻き戻り）は使用量を求めず、印を付けて返す。推測で値を補わない。
# 標準ライブラリだけを使い、外部へ通信しない。
# {"責務":{"module":"検針値の一覧から期間ごとの使用量と巻き戻りを求める"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を検査して日付にする","_check_reading: 検針値が 0 以上の有限の数か検査する","usage_between: 組を検査し、前回との差・巻き戻りを期間ごとに返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
import math
import re

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付にする"},
#  "処理":["文字列でない・形式が違う場合を拒否する","存在しない日付を拒否する","datetime.date にして返す"],
#  "引数":{"value":"検査する文字列","name":"エラー文に出す項目名"},
#  "戻り値":"datetime.date",
#  "エラー":{"ValueError":"文字列でない・形式が違う・存在しない日付の場合"}}
def _parse_date(value, name):
    # 文字列以外は日付として扱わない
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError(f"{name} は YYYY-MM-DD の文字列で指定してください")
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{name} は存在する日付で指定してください") from exc


# {"責務":{"_check_reading":"検針値（int・float）を検査し、float にして返す"},
#  "処理":["bool を拒否する","int・float 以外を拒否する","inf・nan・負の値を拒否する","float にして返す"],
#  "引数":{"value":"検査する検針値","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の float",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の場合"}}
def _check_reading(value, name):
    # bool は int の一種だが、検針値としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return float(value)


# {"責務":{"usage_between":"検針の組を前回との差に直し、使用量と巻き戻りを期間ごとに返す"},
#  "処理":["一覧と各組の形式を検査する","日付が一つずつ新しくなっているか確かめる","前の検針と比べ、増えていれば差を使用量にする","減っていれば使用量を None にして巻き戻りの印を付ける"],
#  "引数":{"readings":"[日付（YYYY-MM-DD）, 検針値] の組の一覧（古い順）"},
#  "戻り値":"期間ごとの辞書の一覧。キーは from・to・usage（数または None）・rollback（真偽）",
#  "エラー":{"ValueError":"一覧でない・組の形式が違う・日付が古い順でない・検針値が不正の場合"}}
def usage_between(readings):
    # 一覧の型を先に確かめる
    if not isinstance(readings, (list, tuple)):
        raise ValueError("readings は一覧で指定してください")

    # 全部の組を先に検査し、途中までの結果を返さないようにする
    parsed = []
    for item in readings:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("readings の要素は [日付, 検針値] の組で指定してください")
        day = _parse_date(item[0], "日付")
        parsed.append((day, _check_reading(item[1], "検針値")))

    # 日付は古い順に並んでいなければならない（並べ替えて推測はしない）
    for before, after in zip(parsed, parsed[1:]):
        if after[0] <= before[0]:
            raise ValueError("readings の日付は古い順に、重複なく並べてください")

    # 前回との差を取り、減っていれば巻き戻りとして使用量を求めない
    rows = []
    for (prev_day, prev_value), (day, value) in zip(parsed, parsed[1:]):
        rollback = value < prev_value
        rows.append({
            "from": prev_day.isoformat(),
            "to": day.isoformat(),
            "usage": None if rollback else value - prev_value,
            "rollback": rollback,
        })
    return rows
