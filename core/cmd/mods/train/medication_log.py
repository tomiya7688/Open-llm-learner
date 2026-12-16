"""服薬の飲み忘れを確認する純粋な関数（U4201）。

外部への通信・ファイルの読み書き・現在時刻の取得はしない。
"""

import datetime

# {
#   "責務": { "missed_doses": "服薬の予定時刻のうち、今日飲まれていない時刻を返す" },
#   "処理": [
#     "scheduleとtakenの形式を検証する",
#     "todayの日付の服薬記録だけを残す",
#     "予定時刻と同じ時刻の記録が無いものを集める",
#     "時刻の昇順に並べ、重複を除いて返す"
#   ],
#   "引数": {
#     "schedule": "予定の時刻（HH:MM の文字列）の一覧",
#     "taken": "飲んだ日時（YYYY-MM-DD HH:MM の文字列）の一覧",
#     "today": "確認する日付（YYYY-MM-DD の文字列）"
#   },
#   "戻り値": { "missed": "飲み忘れの時刻（HH:MM）のlist。昇順で重複なし" },
#   "エラー": {
#     "ValueError": "時刻や日付の形式が不正、または引数の型が文字列の一覧でない"
#   },
#   "補足": [
#     "時刻は完全一致で照合する。近い時刻への読み替えはしない",
#     "today以外の日付の記録は無視する"
#   ]
# }
def missed_doses(schedule, taken, today):
    # 今日の日付を検証する（形式が不正なら例外）
    _parse_date(today, "today")
    # 予定の時刻を検証して集める
    scheduled = [_parse_time(item, "schedule") for item in _as_list(schedule, "schedule")]
    # 記録の一覧を検証する
    records = _as_list(taken, "taken")
    # 今日の記録だけの時刻を集める
    taken_times = set()
    for record in records:
        # 日付と時刻に分けて検証する
        day, clock = _split_record(record)
        if day == today:
            taken_times.add(clock)
    # 予定にあって記録が無いものを残す
    missed = {clock for clock in scheduled if clock not in taken_times}
    return sorted(missed)


# {
#   "責務": { "_as_list": "引数が文字列の一覧であることを確かめて返す" },
#   "処理": ["listまたはtupleか確かめる", "各要素が文字列か確かめる"],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラー文に出す引数名"
#   },
#   "戻り値": { "items": "検査済みの要素のlist" },
#   "エラー": { "ValueError": "listでもtupleでもない、または文字列でない要素がある" },
#   "補足": []
# }
def _as_list(value, name):
    # 一覧の型を確かめる
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} は一覧で指定してください")
    # 各要素が文字列か確かめる
    for item in value:
        if not isinstance(item, str):
            raise ValueError(f"{name} の要素は文字列で指定してください")
    return list(value)


# {
#   "責務": { "_parse_time": "HH:MM の文字列を検証して返す" },
#   "処理": ["HH:MM の形式か確かめる", "時と分の範囲を確かめる", "そのまま返す"],
#   "引数": {
#     "text": "検査する時刻文字列",
#     "name": "エラー文に出す引数名"
#   },
#   "戻り値": { "clock": "検証済みの時刻文字列（HH:MM）" },
#   "エラー": { "ValueError": "形式または範囲が不正" },
#   "補足": []
# }
def _parse_time(text, name):
    # 形式は必ず HH:MM の五文字にする
    # 数字は半角のASCIIだけを受け付ける
    if len(text) != 5 or text[2] != ":" or not text.isascii():
        raise ValueError(f"{name} の時刻は HH:MM で指定してください: {text!r}")
    if not (text[:2].isdigit() and text[3:].isdigit()):
        raise ValueError(f"{name} の時刻は HH:MM で指定してください: {text!r}")
    hour, minute = int(text[:2]), int(text[3:])
    # 時は0から23、分は0から59の範囲にする
    if hour > 23 or minute > 59:
        raise ValueError(f"{name} の時刻が範囲外です: {text!r}")
    return text


# {
#   "責務": { "_split_record": "YYYY-MM-DD HH:MM の記録を日付と時刻に分けて返す" },
#   "処理": ["空白で二つに分ける", "日付の形式を確かめる", "時刻の形式を確かめる"],
#   "引数": { "record": "飲んだ日時の文字列" },
#   "戻り値": { "day_and_clock": "（日付文字列, 時刻文字列）の組" },
#   "エラー": { "ValueError": "空白で二つに分けられない、または形式が不正" },
#   "補足": []
# }
def _split_record(record):
    # 日付と時刻の二つに分ける
    parts = record.split(" ")
    if len(parts) != 2:
        raise ValueError(f"taken は 'YYYY-MM-DD HH:MM' で指定してください: {record!r}")
    day, clock = parts
    # 日付と時刻をそれぞれ検証する
    _parse_date(day, "taken")
    return day, _parse_time(clock, "taken")


# {
#   "責務": { "_parse_date": "YYYY-MM-DD の文字列を実在する日付か検査して返す" },
#   "処理": ["datetime.date.fromisoformatで検査する", "文字列をそのまま返す"],
#   "引数": {
#     "text": "検査する日付文字列",
#     "name": "エラー文に出す引数名"
#   },
#   "戻り値": { "text": "検証済みの日付文字列" },
#   "エラー": { "ValueError": "実在しない日付、または形式が不正" },
#   "補足": ["YYYY-MM-DD の十桁だけを受け付ける"]
# }
def _parse_date(text, name):
    # 十桁の形式と実在する日付かを確かめる
    if not isinstance(text, str) or len(text) != 10:
        raise ValueError(f"{name} の日付は YYYY-MM-DD で指定してください")
    try:
        datetime.date.fromisoformat(text)
    except ValueError as error:
        raise ValueError(f"{name} の日付が不正です: {text!r}") from error
    return text
