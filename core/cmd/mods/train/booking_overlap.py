#!/usr/bin/env python3
# 施設ごとの予約の時刻（HH:MM）から、時間の重なる予約の組だけを返す純粋な関数。外部通信や保存はしない。
import re

_TIME_RE = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")


def _to_minutes(value, label):
    # {"責務":{"_to_minutes":"HH:MM 形式の時刻を 0 時からの分に変換する"},"処理":["文字列で HH:MM 形式か確かめる","時と分を取り出して分に換算する"],"引数":{"value":"検証する時刻文字列","label":"エラー文に使う項目名"},"戻り値":{"minutes":"0 時からの分（整数）"},"エラー":{"ValueError":"文字列でない・HH:MM 形式でない・存在しない時刻"},"副作用":{}}
    if not isinstance(value, str) or not _TIME_RE.fullmatch(value):
        raise ValueError("%sは HH:MM 形式の文字列で指定してください: %r" % (label, value))
    hour, minute = value.split(":")
    return int(hour) * 60 + int(minute)


# {"責務":{"find_overlaps":"施設ごとの予約の時刻から、同じ施設で時間の重なる予約の組を返す"},"処理":["予約の一覧が list であることを確かめる","各予約の施設名と開始・終了時刻を検証する","開始が終了より前か確かめる","同じ施設の予約どうしを組にして、時間が重なるものを集める"],"引数":{"bookings":"予約の辞書の list（各辞書は facility・start・end を持つ。start と end は HH:MM）"},"戻り値":{"pairs":"重なる予約の組（bookings の位置の (i, j)、i < j の tuple の list。位置の昇順）"},"エラー":{"ValueError":"一覧や予約の形式が不正・開始が終了以上"},"副作用":{},"補足":["終了時刻ちょうどに始まる予約は重ならない扱いにする","日をまたぐ予約は扱わず、開始が終了以上ならエラーにする","比較は全組を調べる O(n^2) の単純な方法にする"]}
def find_overlaps(bookings):
    # 予約の一覧が list でなければ、組を作れないので弾く
    if not isinstance(bookings, list):
        raise ValueError("予約は list で指定してください")
    parsed = []
    for index, booking in enumerate(bookings, start=1):
        if not isinstance(booking, dict):
            raise ValueError("%d件目の予約は辞書で指定してください" % index)
        facility = booking.get("facility")
        # 施設名は空でない文字列にする
        if not isinstance(facility, str) or facility.strip() == "":
            raise ValueError("%d件目の施設名は空でない文字列で指定してください: %r" % (index, facility))
        start = _to_minutes(booking.get("start"), "%d件目の開始時刻" % index)
        end = _to_minutes(booking.get("end"), "%d件目の終了時刻" % index)
        # 日をまたぐ予約は扱わないので、開始が終了より前であることを確かめる
        if start >= end:
            raise ValueError("%d件目の開始時刻は終了時刻より前にしてください" % index)
        parsed.append((facility, start, end))
    # 同じ施設の予約どうしで、時間が重なる組を集める
    pairs = []
    for i in range(len(parsed)):
        facility_a, start_a, end_a = parsed[i]
        for j in range(i + 1, len(parsed)):
            facility_b, start_b, end_b = parsed[j]
            # 施設が違えば重ならない扱いにする
            if facility_a != facility_b:
                continue
            # 半開区間として、終了ちょうどの開始は重ならないとする
            if start_a < end_b and start_b < end_a:
                pairs.append((i, j))
    return pairs
