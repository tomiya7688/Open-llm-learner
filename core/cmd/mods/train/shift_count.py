# 夜勤の回数集計（U4721）。一か月の勤務の記録を受け取り、夜勤の回数と休みの日数を返す。
# 外部への通信・保存・現在日付の取得は行わない。
# 判断（設計書に無い値）: 勤務の種類は「夜勤」「日勤」「休み」の三つだけを認める。日付は YYYY-MM-DD で、同じ日付の重複は拒否する。
# {"責務":{"module":"勤務の記録から夜勤の回数と休みの日数を数える"},
#  "処理":["_parse_date: 日付文字列を検査する","_check_records: 空の一覧・重複・未知の勤務の種類を拒否する","shift_counts: 日付順に並べて夜勤と休みを数える"],
#  "補足":"日勤は数えない。日付順に読むのは、重複の検出と読み順を揃えるため。"}
import datetime

# 認める勤務の種類（判断: 設計書に無い三種類を仮に決める）
ALLOWED_SHIFTS = ("夜勤", "日勤", "休み")


# {"責務":{"_parse_date":"YYYY-MM-DD の日付文字列を date に変換する"},
#  "処理":["文字列でなければ拒否する","date.fromisoformat で読み、失敗すれば拒否する"],
#  "引数":{"text":"日付の文字列"},
#  "戻り値":{"date":"変換した日付"},
#  "エラー":"文字列でない、または日付として読めない時は ValueError"}
def _parse_date(text):
    if not isinstance(text, str):
        raise ValueError("日付は文字列（YYYY-MM-DD）で指定してください")
    try:
        return datetime.date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"日付の形式が正しくありません: {text}") from exc


# {"責務":{"_check_records":"勤務の記録の一覧を検査し、日付順の一覧にして返す"},
#  "処理":["一覧が空なら拒否する","各行の日付と勤務の種類を検査する","日付の重複を拒否する","日付順に並べ替える"],
#  "引数":{"records":"(日付文字列, 勤務の種類) の並び"},
#  "戻り値":{"rows":"(date, 勤務の種類) を日付順に並べた一覧"},
#  "エラー":"空の一覧、不正な日付、未知の勤務の種類、重複した日付の時は ValueError"}
def _check_records(records):
    if records is None or len(records) == 0:
        raise ValueError("勤務の記録が空です")

    rows = []
    seen = set()
    for record in records:
        if not isinstance(record, (tuple, list)) or len(record) != 2:
            raise ValueError("勤務の記録は (日付, 勤務の種類) の組で指定してください")
        day = _parse_date(record[0])
        shift = record[1]
        if shift not in ALLOWED_SHIFTS:
            raise ValueError(f"勤務の種類が正しくありません: {shift}")
        # 同じ日に二つの記録がある時は、どちらが正しいか決められないので拒否する
        if day in seen:
            raise ValueError(f"同じ日付の記録が重複しています: {record[0]}")
        seen.add(day)
        rows.append((day, shift))

    # 日付順に並べ替えて返す
    rows.sort(key=lambda row: row[0])
    return rows


# {"責務":{"shift_counts":"一か月の勤務の記録から夜勤の回数と休みの日数を数える"},
#  "処理":["勤務の記録を検査し、日付順に並べる","夜勤の行を数える","休みの行を数える"],
#  "引数":{"records":"(日付文字列 YYYY-MM-DD, 勤務の種類) の並び。勤務の種類は 夜勤・日勤・休み"},
#  "戻り値":{"night_shifts":"夜勤の回数（整数）","days_off":"休みの日数（整数）"},
#  "エラー":"記録が空、日付が不正、勤務の種類が未知、日付が重複する時は ValueError"}
def shift_counts(records):
    rows = _check_records(records)

    # 夜勤と休みの行をそれぞれ数える
    night_shifts = sum(1 for _, shift in rows if shift == "夜勤")
    days_off = sum(1 for _, shift in rows if shift == "休み")

    return {"night_shifts": night_shifts, "days_off": days_off}
