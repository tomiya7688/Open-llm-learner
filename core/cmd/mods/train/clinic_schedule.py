# 通院の予定の一覧（U4212）。最初の日付と間隔の週数から、通院予定の日付を並べる。
# 日付は YYYY-MM-DD の文字列で受け取り、結果も同じ形式で返す。現在の日付は使わない。
# 標準ライブラリだけを使い、外部へ通信しない。
# {"責務":{"module":"最初の日付と週の間隔から通院予定の日付の一覧を作る"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を検査して日付にする","_check_int: 整数を検査する","clinic_visits: 間隔の週数を日数にして、開始日から等間隔の日付を作る"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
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


# {"責務":{"_check_int":"整数（bool を除く）を検査し、下限を満たすか確かめる"},
#  "処理":["bool を拒否する","int 以外を拒否する","下限未満を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","minimum":"許す最小の値"},
#  "戻り値":"検査を通った int",
#  "エラー":{"ValueError":"整数でない・下限未満の場合"}}
def _check_int(value, name, minimum):
    # bool は int の一種だが、週数や回数としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return value


# {"責務":{"clinic_visits":"開始日から間隔の週数ごとの通院予定日を、指定の回数分返す"},
#  "処理":["start を日付にする","interval_weeks は 1 以上の整数か検査する","count は 0 以上の整数か検査する","開始日に 7 日 × 週数 × 回目を足して日付を作る"],
#  "引数":{"start":"最初の通院日（YYYY-MM-DD）","interval_weeks":"通院の間隔の週数（1 以上の整数）","count":"返す回数（0 以上の整数）"},
#  "戻り値":"YYYY-MM-DD の文字列の一覧（古い順）",
#  "エラー":{"ValueError":"start の形式が違う、または週数・回数が整数でない・範囲外の場合"}}
def clinic_visits(start, interval_weeks, count):
    # 先に入力を全部検査し、途中の結果を返さないようにする
    start_date = _parse_date(start, "start")
    weeks = _check_int(interval_weeks, "interval_weeks", 1)
    times = _check_int(count, "count", 0)

    step = datetime.timedelta(weeks=weeks)
    return [(start_date + step * index).isoformat() for index in range(times)]
