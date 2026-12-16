#!/usr/bin/env python3
# 乗り継ぎの待ち時間（分）を求める純粋な関数。外部接続はしない。
# {"責務":{"transfer_wait":"到着と出発の時刻（HH:MM）から、乗り継ぎの待ち時間を分で求める"},
#  "処理":["両方の時刻が HH:MM の形かを確かめる","分に直して差を求める","出発が到着より前なら、翌日として一日分（1440分）を足す"],
#  "引数":{"arrival":"到着の時刻（HH:MM）","departure":"出発の時刻（HH:MM）"},
#  "戻り値":"待ち時間（分、整数）",
#  "エラー":"HH:MM の形でない、文字列でない場合は ValueError",
#  "副作用":{}}

import re

# 一日の分数
MINUTES_PER_DAY = 24 * 60
# 時刻の形（00:00〜23:59）
TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


def _to_minutes(value, name):
    # {"責務":{"_to_minutes":"HH:MM の時刻を、0時からの分に直す"},"引数":{"value":"HH:MM の文字列","name":"エラー表示用の名前"},"戻り値":"0時からの分（整数）","エラー":"文字列でない、形が違う場合は ValueError","副作用":{}}
    if not isinstance(value, str):
        raise ValueError(name + " は文字列（HH:MM）で与えてください")
    match = TIME_PATTERN.match(value)
    if match is None:
        raise ValueError(name + " は HH:MM の形にしてください: " + repr(value))
    return int(match.group(1)) * 60 + int(match.group(2))


def transfer_wait(arrival, departure):
    # {"責務":{"transfer_wait":"乗り継ぎの待ち時間を分で返す"},"処理":["両方の時刻を分に直す","出発から到着を引く","負の値なら翌日の分を足す"],"引数":{"arrival":"到着の時刻（HH:MM）","departure":"出発の時刻（HH:MM）"},"戻り値":"待ち時間（分、整数）","エラー":"時刻の形が違う場合は ValueError","補足":"出発と到着が同じ時刻なら待ち時間は0分とする","副作用":{}}
    arrive_min = _to_minutes(arrival, "到着の時刻")
    depart_min = _to_minutes(departure, "出発の時刻")
    wait = depart_min - arrive_min
    # 出発が到着より前の時刻なら、日をまたいで翌日の出発とみなす
    if wait < 0:
        wait += MINUTES_PER_DAY
    return wait
