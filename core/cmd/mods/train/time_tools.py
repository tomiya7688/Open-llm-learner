# 時間と暦の部品（U2202）。旧暦の換算・潮汐の表示・時刻表・成長曲線の差・予約の重複・メトロノームの記録を扱う。標準ライブラリだけを使う。
# {"責務":{"time_tools":"時間と暦の計算と表示を、外部通信なしで行う"},
#  "処理":["旧暦は利用者の対応表を引数で受けて換算する（天文計算はしない）","潮汐は入力された点を並べて表示するだけで推算しない","予約の重複は時間帯の区間の重なりで検査する","成長曲線は標準値の表を引数で受けて差を返す"],
#  "引数":{},"戻り値":"各関数は表示用の文字列と計算の内訳を含む辞書を返す（予約の重複とメトロノームの追加は一覧）",
#  "副作用":{"ファイル":"なし","通信":"なし"}}

import datetime
import math
import re

# 日付（YYYY-MM-DD）と時刻（HH:MM, 00:00〜23:59）の形
_DATE_PATTERN = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_TIME_PATTERN = re.compile(r"([01][0-9]|2[0-3]):([0-5][0-9])")
# メトロノームのテンポの範囲（BPM）と、一回の練習の上限（分）
_BPM_MIN = 20
_BPM_MAX = 300
_MINUTES_MAX = 1440


# {"責務":{"_parse_date":"日付の入力を datetime.date にそろえる"},
#  "処理":["date 型はそのまま返す（時刻付きの datetime は拒否する）","文字列は YYYY-MM-DD の形だけ受ける","存在しない日付（2月30日など）を拒否する"],
#  "引数":{"value":"datetime.date か YYYY-MM-DD の文字列"},
#  "戻り値":"datetime.date",
#  "エラー":"形式違い・存在しない日付・時刻付きの datetime は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _parse_date(value):
    # 時刻付きの datetime は日付だけの計算に混ぜられないので拒否する
    if isinstance(value, datetime.datetime):
        raise ValueError("日付だけを渡してください（時刻付きは不可）")
    if isinstance(value, datetime.date):
        return value
    if not isinstance(value, str):
        raise ValueError("日付は YYYY-MM-DD の文字列か date だけです")
    match = _DATE_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError("日付の形は YYYY-MM-DD です")
    try:
        return datetime.date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    except ValueError as exc:
        raise ValueError("存在しない日付です: " + value) from exc


# {"責務":{"_parse_time":"HH:MM の時刻を、0時からの分数にそろえる"},
#  "処理":["文字列の形（HH:MM）を検査する","時と分を分数に直す"],
#  "引数":{"value":"HH:MM の文字列"},
#  "戻り値":"0時からの分数（整数）",
#  "エラー":"形式違い（24:00 や 9:5 など）は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _parse_time(value):
    if not isinstance(value, str):
        raise ValueError("時刻は HH:MM の文字列だけです")
    match = _TIME_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError("時刻の形は HH:MM です（00:00〜23:59）")
    return int(match.group(1)) * 60 + int(match.group(2))


# {"責務":{"_format_minutes":"0時からの分数を HH:MM の文字列に戻す"},
#  "処理":["時と分に分ける","二桁にそろえて連結する"],
#  "引数":{"minutes":"0時からの分数（0〜1439）"},
#  "戻り値":"HH:MM の文字列",
#  "副作用":{"ファイル":"なし"}}
def _format_minutes(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


# {"責務":{"_check_number":"有限の数（bool を除く）であることを確かめる"},
#  "処理":["bool を除外する（True を 1 として扱わない）","int か float かを確かめる","NaN と無限大を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"検査を通った値（そのまま）",
#  "エラー":"数でない・有限でない場合は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数だけです")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数だけです（NaN や無限大は不可）")
    return value


# {"責務":{"_check_int":"整数（bool を除く）であることを確かめる"},
#  "処理":["bool を除外する","int 型かを確かめる"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"検査を通った値（そのまま）",
#  "エラー":"整数でない場合は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数だけです")
    return value


# {"責務":{"_check_lunar_table":"旧暦の対応表を検査し、照合しやすい形に直す"},
#  "処理":["空の表を拒否する","各行の太陽暦の日付・年・月（1〜12）・日（1〜30）・閏月の有無を検査する","太陽暦の日付の重複と、旧暦の同じ日の重複を拒否する"],
#  "引数":{"table":"対応表。各行は solar（YYYY-MM-DD）、year、month、day、leap（省略時は False）を持つ辞書の列"},
#  "戻り値":"正規化した行の列（辞書の列）",
#  "エラー":"空・形式違い・重複は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_lunar_table(table):
    if not isinstance(table, (list, tuple)) or len(table) == 0:
        raise ValueError("旧暦の対応表は空にできません")
    rows = []
    seen_solar = set()
    seen_lunar = set()
    for row in table:
        if not isinstance(row, dict):
            raise ValueError("対応表の行は辞書だけです")
        solar = _parse_date(row.get("solar"))
        year = _check_int(row.get("year"), "旧暦の年")
        month = _check_int(row.get("month"), "旧暦の月")
        day = _check_int(row.get("day"), "旧暦の日")
        leap = row.get("leap", False)
        if not isinstance(leap, bool):
            raise ValueError("閏月の値は True か False だけです")
        if not 1 <= month <= 12:
            raise ValueError("旧暦の月は 1〜12 です")
        if not 1 <= day <= 30:
            raise ValueError("旧暦の日は 1〜30 です")
        # 同じ太陽暦の日や同じ旧暦の日が二つあると換算が一意に決まらないので拒否する
        if solar in seen_solar:
            raise ValueError("太陽暦の日付が重複しています: " + solar.isoformat())
        lunar_key = (year, month, day, leap)
        if lunar_key in seen_lunar:
            raise ValueError("旧暦の日付が重複しています")
        seen_solar.add(solar)
        seen_lunar.add(lunar_key)
        rows.append({"solar": solar, "year": year, "month": month, "day": day, "leap": leap})
    return rows


# {"責務":{"_lunar_text":"旧暦の日付を、利用者が読む文字列にする"},
#  "処理":["閏月なら「閏」を月の前に付ける","年・月・日を並べる"],
#  "引数":{"year":"旧暦の年","month":"旧暦の月","day":"旧暦の日","leap":"閏月かどうか"},
#  "戻り値":"例: 旧暦 2025年 閏6月 3日 の形の文字列",
#  "副作用":{"ファイル":"なし"}}
def _lunar_text(year, month, day, leap):
    prefix = "閏" if leap else ""
    return f"旧暦 {year}年 {prefix}{month}月 {day}日"


# {"責務":{"solar_to_lunar":"太陽暦の日付を、利用者の対応表で旧暦に換算する"},
#  "処理":["太陽暦の日付を検査する","対応表を検査して、その日の行を探す","表にない日付は換算せず ValueError にする（天文計算はしない）","表示用の文字列と、使った表の行（根拠）を返す"],
#  "引数":{"solar":"太陽暦の日付（YYYY-MM-DD の文字列か date）","table":"旧暦の対応表（_check_lunar_table と同じ形）"},
#  "戻り値":"辞書（solar: 太陽暦の文字列、lunar: 年・月・日・閏月、text: 表示用の文字列、basis: 使った表の行）",
#  "エラー":"表にない日付・表の不正は ValueError",
#  "副作用":{"ファイル":"なし"}}
def solar_to_lunar(solar, table):
    target = _parse_date(solar)
    rows = _check_lunar_table(table)
    for row in rows:
        if row["solar"] == target:
            text = _lunar_text(row["year"], row["month"], row["day"], row["leap"])
            return {
                "solar": target.isoformat(),
                "lunar": {"year": row["year"], "month": row["month"], "day": row["day"], "leap": row["leap"]},
                "text": target.isoformat() + " は " + text,
                "basis": {"solar": row["solar"].isoformat()},
            }
    raise ValueError("対応表にない日付は換算できません: " + target.isoformat())


# {"責務":{"lunar_to_solar":"旧暦の日付を、利用者の対応表で太陽暦に換算する"},
#  "処理":["旧暦の年・月・日・閏月を検査する","対応表を検査して、一致する行を探す","表にない日付は換算せず ValueError にする","表示用の文字列と、使った表の行（根拠）を返す"],
#  "引数":{"year":"旧暦の年（整数）","month":"旧暦の月（1〜12）","day":"旧暦の日（1〜30）","leap":"閏月なら True","table":"旧暦の対応表（_check_lunar_table と同じ形）"},
#  "戻り値":"辞書（solar: 太陽暦の文字列、lunar: 年・月・日・閏月、text: 表示用の文字列、basis: 使った表の行）",
#  "エラー":"表にない日付・表の不正・範囲外の値は ValueError",
#  "副作用":{"ファイル":"なし"}}
def lunar_to_solar(year, month, day, leap, table):
    year = _check_int(year, "旧暦の年")
    month = _check_int(month, "旧暦の月")
    day = _check_int(day, "旧暦の日")
    if not isinstance(leap, bool):
        raise ValueError("閏月の値は True か False だけです")
    if not 1 <= month <= 12:
        raise ValueError("旧暦の月は 1〜12 です")
    if not 1 <= day <= 30:
        raise ValueError("旧暦の日は 1〜30 です")
    rows = _check_lunar_table(table)
    for row in rows:
        if row["year"] == year and row["month"] == month and row["day"] == day and row["leap"] == leap:
            text = _lunar_text(year, month, day, leap)
            return {
                "solar": row["solar"].isoformat(),
                "lunar": {"year": year, "month": month, "day": day, "leap": leap},
                "text": text + " は " + row["solar"].isoformat(),
                "basis": {"solar": row["solar"].isoformat()},
            }
    raise ValueError("対応表にない旧暦の日付は換算できません: " + _lunar_text(year, month, day, leap))


# {"責務":{"tide_points_display":"利用者が入力した時刻と潮位の点を、並べて表示する（推算はしない）"},
#  "処理":["各点の時刻（HH:MM）と潮位（有限の数）を検査する","同じ時刻の重複を拒否する","時刻順に並べる","最高と最低の点を、入力された点の中から選ぶ"],
#  "引数":{"points":"(時刻の文字列, 潮位の数) の組の列（潮位の単位は cm）"},
#  "戻り値":"辞書（points: 時刻順の点、max と min: 最高と最低の点、text: 表示用の表、note: 推算していない旨）",
#  "エラー":"空・形式違い・時刻の重複は ValueError",
#  "副作用":{"ファイル":"なし"}}
def tide_points_display(points):
    if not isinstance(points, (list, tuple)) or len(points) == 0:
        raise ValueError("潮位の点は一つ以上必要です")
    rows = []
    seen = set()
    for point in points:
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            raise ValueError("潮位の点は (時刻, 潮位) の組です")
        time_text, height = point
        minutes = _parse_time(time_text)
        height = _check_number(height, "潮位")
        if minutes in seen:
            raise ValueError("同じ時刻の点が二つあります: " + time_text)
        seen.add(minutes)
        rows.append((minutes, time_text, height))
    rows.sort(key=lambda row: row[0])
    # max と min は入力された点の中から選ぶ（同じ値なら時刻が早い方）
    highest = max(rows, key=lambda row: row[2])
    lowest = min(rows, key=lambda row: row[2])
    lines = [f"{time_text}  {height:g} cm" for _, time_text, height in rows]
    return {
        "points": [{"time": time_text, "height_cm": height} for _, time_text, height in rows],
        "max": {"time": highest[1], "height_cm": highest[2]},
        "min": {"time": lowest[1], "height_cm": lowest[2]},
        "text": "\n".join(lines),
        "note": "入力された点を並べただけで、推算はしていません",
    }


# {"責務":{"build_timetable":"時刻と内容の一覧から、時刻順の時刻表を作る"},
#  "処理":["各行の時刻（HH:MM）と内容（空でない文字列）を検査する","時刻順に並べる（同じ時刻は入力の順）","表示用の行の文字列を作る"],
#  "引数":{"rows":"(時刻の文字列, 内容の文字列) の組の列"},
#  "戻り値":"辞書（rows: 時刻順の {time, item} の列、text: 表示用の文字列）",
#  "エラー":"空・形式違い・空の内容は ValueError",
#  "副作用":{"ファイル":"なし"}}
def build_timetable(rows):
    if not isinstance(rows, (list, tuple)) or len(rows) == 0:
        raise ValueError("時刻表の行は一つ以上必要です")
    items = []
    for index, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            raise ValueError("時刻表の行は (時刻, 内容) の組です")
        time_text, item = row
        minutes = _parse_time(time_text)
        if not isinstance(item, str) or item.strip() == "":
            raise ValueError("内容は空でない文字列です")
        # index を入れておくと、同じ時刻の行は入力の順のまま並ぶ
        items.append((minutes, index, time_text, item))
    items.sort()
    return {
        "rows": [{"time": time_text, "item": item} for _, _, time_text, item in items],
        "text": "\n".join(f"{time_text}  {item}" for _, _, time_text, item in items),
    }


# {"責務":{"_check_growth_table":"成長曲線の標準値の表を検査し、月齢から値を引ける辞書にする"},
#  "処理":["空の表を拒否する","各行の月齢（0以上の整数）と標準値（正の有限の数）を検査する","月齢の重複を拒否する"],
#  "引数":{"table":"標準値の表。各行は month（月齢）と value（標準値）を持つ辞書の列"},
#  "戻り値":"{月齢: 標準値} の辞書",
#  "エラー":"空・形式違い・月齢の重複は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_growth_table(table):
    if not isinstance(table, (list, tuple)) or len(table) == 0:
        raise ValueError("標準値の表は空にできません")
    values = {}
    for row in table:
        if not isinstance(row, dict):
            raise ValueError("標準値の表の行は辞書だけです")
        month = _check_int(row.get("month"), "月齢")
        if month < 0:
            raise ValueError("月齢は 0 以上です")
        value = _check_number(row.get("value"), "標準値")
        if value <= 0:
            raise ValueError("標準値は正の数だけです")
        if month in values:
            raise ValueError("月齢が重複しています: " + str(month))
        values[month] = value
    return values


# {"責務":{"growth_difference":"測定値と、利用者が渡した標準値の表との差を返す（判定はしない）"},
#  "処理":["月齢と測定値を検査する","標準値の表を検査する","月齢の標準値を探して、差と比（%）を計算する","表示用の文字列を作る"],
#  "引数":{"age_months":"月齢（0以上の整数）","measured":"測定値（正の有限の数）","standard_table":"標準値の表（month と value の辞書の列）","unit":"単位の文字列（表示用、省略可）"},
#  "戻り値":"辞書（month、measured、standard、difference（測定値−標準値）、percent（標準値に対する比）、text）",
#  "エラー":"表にない月齢・形式違い・不正な表は ValueError",
#  "副作用":{"ファイル":"なし"}}
def growth_difference(age_months, measured, standard_table, unit=""):
    age = _check_int(age_months, "月齢")
    if age < 0:
        raise ValueError("月齢は 0 以上です")
    measured_value = _check_number(measured, "測定値")
    if measured_value <= 0:
        raise ValueError("測定値は正の数だけです")
    if not isinstance(unit, str):
        raise ValueError("単位は文字列だけです")
    table = _check_growth_table(standard_table)
    if age not in table:
        raise ValueError("標準値の表にない月齢です: " + str(age))
    standard = table[age]
    difference = measured_value - standard
    percent = measured_value / standard * 100
    text = (
        f"{age}か月: 測定 {measured_value:g}{unit}、標準 {standard:g}{unit}、"
        f"差 {difference:+g}{unit}（標準値の {percent:.1f}%）"
    )
    return {
        "month": age,
        "measured": measured_value,
        "standard": standard,
        "difference": difference,
        "percent": percent,
        "text": text,
    }


# {"責務":{"find_overlapping_bookings":"予約の時間帯（区間）が重なる組を見つける"},
#  "処理":["各予約の id（空でない文字列）と時間帯（HH:MM）を検査する","開始が終了より前かを確かめる","二つの区間の共通部分が正の長さなら重なりとする（端が接するだけは重ならない）"],
#  "引数":{"bookings":"{id, start, end} の辞書の列（start と end は HH:MM、end は start より後）"},
#  "戻り値":"辞書（overlaps: 重なる組の {a, b, range} の列、text: 表示用の文字列）",
#  "エラー":"形式違い・終了が開始以前は ValueError",
#  "副作用":{"ファイル":"なし"}}
def find_overlapping_bookings(bookings):
    if not isinstance(bookings, (list, tuple)):
        raise ValueError("予約は一覧で渡してください")
    items = []
    for booking in bookings:
        if not isinstance(booking, dict):
            raise ValueError("予約は辞書（id, start, end）だけです")
        booking_id = booking.get("id")
        if not isinstance(booking_id, str) or booking_id.strip() == "":
            raise ValueError("予約の id は空でない文字列です")
        start = _parse_time(booking.get("start"))
        end = _parse_time(booking.get("end"))
        if start >= end:
            raise ValueError("終了は開始より後にしてください: " + booking_id)
        items.append((booking_id, start, end))
    overlaps = []
    # 全ての組を入力の順（i < j）で調べる。件数が少ない予約の検査を想定する
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            id_a, start_a, end_a = items[i]
            id_b, start_b, end_b = items[j]
            # 共通部分の開始と終了。終了が開始より後なら、正の長さで重なっている
            low = max(start_a, start_b)
            high = min(end_a, end_b)
            if low < high:
                overlaps.append({"a": id_a, "b": id_b, "range": f"{_format_minutes(low)}-{_format_minutes(high)}"})
    if overlaps:
        text = "\n".join(f"{o['a']} と {o['b']}: {o['range']}" for o in overlaps)
    else:
        text = "重なりはありません"
    return {"overlaps": overlaps, "text": text}


# {"責務":{"_check_metronome_record":"メトロノームの練習の一件を検査し、正規化する"},
#  "処理":["日付（YYYY-MM-DD）を検査する","テンポ（20〜300 の整数）を検査する","時間（0より大きく1440分以下の数）を検査する"],
#  "引数":{"record":"{date, bpm, minutes} の辞書"},
#  "戻り値":"正規化した辞書（date は YYYY-MM-DD の文字列）",
#  "エラー":"形式違い・範囲外は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_metronome_record(record):
    if not isinstance(record, dict):
        raise ValueError("練習の記録は辞書だけです")
    practice_date = _parse_date(record.get("date"))
    bpm = _check_int(record.get("bpm"), "テンポ")
    if not _BPM_MIN <= bpm <= _BPM_MAX:
        raise ValueError(f"テンポは {_BPM_MIN}〜{_BPM_MAX} BPM です")
    minutes = _check_number(record.get("minutes"), "時間")
    if not 0 < minutes <= _MINUTES_MAX:
        raise ValueError(f"時間は 0 より大きく {_MINUTES_MAX} 分以下です")
    return {"date": practice_date.isoformat(), "bpm": bpm, "minutes": minutes}


# {"責務":{"add_metronome_record":"メトロノームの練習の記録を一件足した新しい一覧を返す"},
#  "処理":["既存の記録を全て検査する","新しい一件を検査して末尾に足す","元の一覧は変えず、新しい一覧を返す"],
#  "引数":{"log":"既存の記録の列（{date, bpm, minutes} の辞書の列）","practice_date":"練習の日付","bpm":"テンポ（20〜300 の整数）","minutes":"練習の時間（分）"},
#  "戻り値":"記録を足した新しい一覧（元の一覧は変えない）",
#  "エラー":"形式違い・範囲外は ValueError",
#  "副作用":{"ファイル":"なし（引数の一覧は変更しない）"}}
def add_metronome_record(log, practice_date, bpm, minutes):
    if not isinstance(log, (list, tuple)):
        raise ValueError("記録は一覧で渡してください")
    records = [_check_metronome_record(entry) for entry in log]
    records.append(_check_metronome_record({"date": practice_date, "bpm": bpm, "minutes": minutes}))
    return records


# {"責務":{"summarize_metronome_log":"メトロノームの記録を集計し、表示用の文字列を作る"},
#  "処理":["全ての記録を検査する","回数・合計時間・最高テンポを数える","平均テンポを時間で重み付けして求める（記録が無いときは None）"],
#  "引数":{"log":"記録の列（{date, bpm, minutes} の辞書の列）"},
#  "戻り値":"辞書（sessions: 回数、total_minutes: 合計時間、max_bpm: 最高テンポ、weighted_average_bpm: 時間で重み付けした平均、text: 表示用の文字列）",
#  "エラー":"形式違いは ValueError",
#  "副作用":{"ファイル":"なし"}}
def summarize_metronome_log(log):
    if not isinstance(log, (list, tuple)):
        raise ValueError("記録は一覧で渡してください")
    records = [_check_metronome_record(entry) for entry in log]
    if not records:
        return {
            "sessions": 0,
            "total_minutes": 0,
            "max_bpm": None,
            "weighted_average_bpm": None,
            "text": "記録はまだありません",
        }
    total = sum(r["minutes"] for r in records)
    max_bpm = max(r["bpm"] for r in records)
    # 合計時間は正の数だけなので、0 で割ることはない
    average = sum(r["bpm"] * r["minutes"] for r in records) / total
    text = f"{len(records)}回、合計 {total:g} 分、最高 {max_bpm} BPM、平均 {average:.1f} BPM（時間で重み付け）"
    return {
        "sessions": len(records),
        "total_minutes": total,
        "max_bpm": max_bpm,
        "weighted_average_bpm": round(average, 1),
        "text": text,
    }
