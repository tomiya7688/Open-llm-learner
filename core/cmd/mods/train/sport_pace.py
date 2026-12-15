# 練習の距離と時間の集計（U3608）。日付・種目・時間（分）・距離（m、省略可）の行から、種目別・週別の合計と 100m あたりのペースを出す純粋な関数。
# 決めた点: 日付は ISO の日付文字列か date。週は ISO 週（月曜始まり）で "YYYY-Www" と書く。ペースは距離のある行だけで計算し、小数第1位を四捨五入（ROUND_HALF_UP）する。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な入力は ValueError で止める。
import datetime
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":"数の一つを検査し、float にして返す（bool と文字列は拒否し、NaN・無限大も拒否する）",
#  "処理":["bool と int・float 以外を ValueError で拒否する","float に変換し、範囲外の大きさ（OverflowError）も ValueError にする","有限でない値を ValueError で拒否する"],
#  "引数":{"x":"検査する数","name":"エラー文に使う項目名"},
#  "戻り値":{"float":"検査して変換した数"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"数が int・float 以外、bool、または有限でない場合"}}
def _number(x, name):
    # bool は int の一種だが、数として扱わない
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    try:
        v = float(x)
    except OverflowError:
        raise ValueError(f"{name} が大きすぎます")
    if not math.isfinite(v):
        raise ValueError(f"{name} は有限な値で指定してください")
    return v


# {"責務":"日付を一つ検査し、datetime.date にして返す（date はそのまま、文字列は ISO の日付として読む）",
#  "処理":["date の実体ならそのまま返す（datetime は日付として扱わず拒否する）","文字列なら date.fromisoformat で読む","それ以外や読めない文字列は ValueError にする"],
#  "引数":{"d":"検査する日付（date か ISO の日付文字列）"},
#  "戻り値":{"date":"検査して変換した日付"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"日付として読めない場合"}}
def _date(d):
    if isinstance(d, datetime.datetime):
        raise ValueError("日付は date か ISO の日付文字列で指定してください")
    if isinstance(d, datetime.date):
        return d
    if isinstance(d, str):
        try:
            return datetime.date.fromisoformat(d)
        except ValueError:
            pass
    raise ValueError(f"日付 {d!r} は ISO の日付（YYYY-MM-DD）で指定してください")


# {"責務":"一つの行を検査し、日付・種目・時間・距離を取り出す（距離は省略可）",
#  "処理":["行が dict であることを確かめる","date・event・minutes を取り出して検査する","minutes は 0 より大きいことを確かめる","meters が None でなければ 0 より大きい数であることを確かめる"],
#  "引数":{"row":"日付・種目・時間・距離を持つ dict（距離は meters、省略可）","i":"行の番号（エラー文に使う）"},
#  "戻り値":{"tuple":"(date, 種目名, 時間（分）, 距離（m）または None)"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"行が dict でない、必要な項目が無い、値が不正な場合"}}
def _row(row, i):
    if not isinstance(row, dict):
        raise ValueError(f"行 {i} は dict で指定してください")
    for key in ("date", "event", "minutes"):
        if key not in row:
            raise ValueError(f"行 {i} に {key} がありません")
    day = _date(row["date"])
    event = row["event"]
    if not isinstance(event, str) or event == "":
        raise ValueError(f"行 {i} の種目は空でない文字列で指定してください")
    minutes = _number(row["minutes"], f"行 {i} の時間")
    if minutes <= 0:
        raise ValueError(f"行 {i} の時間は 0 より大きい必要があります")
    meters = row.get("meters")
    if meters is not None:
        meters = _number(meters, f"行 {i} の距離")
        if meters <= 0:
            raise ValueError(f"行 {i} の距離は 0 より大きい必要があります")
    return day, event, minutes, meters


# {"責務":"数を小数第1位に四捨五入する（半分は切り上げ、None はそのまま None）",
#  "処理":["Decimal にして小数第1位へ ROUND_HALF_UP で丸める"],
#  "引数":{"x":"丸める数（float）または None"},
#  "戻り値":{"float":"小数第1位に丸めた数、または None"},
#  "副作用":"なし",
#  "エラー":{}}
def _round1(x):
    if x is None:
        return None
    return float(Decimal(repr(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# {"責務":"練習の行の列から、種目別・週別の合計と 100m あたりのペースを出す",
#  "処理":["rows が list か tuple であることを確かめ、各行を検査する","種目ごとに時間と距離を合計し、距離のある行の時間と距離からペース（分／100m）を出す","日付の ISO 週（月曜始まり）ごとに時間と距離を合計する","種目と週の並びは名前順（週は日付順）にする"],
#  "引数":{"rows":"行の list か tuple。各行は date（ISO 文字列か date）・event（種目名）・minutes（時間、0 より大きい数）・meters（距離、0 より大きい数、省略可または None）を持つ dict"},
#  "戻り値":{"dict":"by_event（種目名をキーに minutes・meters・pace_min_per_100m を持つ dict。ペースは距離のある行が無ければ None）と by_week（\"YYYY-Www\" をキーに minutes・meters を持つ dict）"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"rows が list・tuple でない、行が不正（dict でない、項目が無い、日付・種目・時間・距離が不正）な場合"},
#  "補足":"種目の合計時間は距離の無い行も含む。ペースは距離のある行だけの時間÷距離で出す"}
def summarize_practice(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は list か tuple で指定してください")
    parsed = [_row(r, i) for i, r in enumerate(rows)]

    by_event = {}
    by_week = {}
    for day, event, minutes, meters in parsed:
        # 種目ごとの合計。ペース用に距離のある行の時間と距離も別に持つ
        ev = by_event.setdefault(event, {"minutes": 0.0, "meters": 0.0, "_paced_minutes": 0.0, "_paced_meters": 0.0})
        ev["minutes"] += minutes
        if meters is not None:
            ev["meters"] += meters
            ev["_paced_minutes"] += minutes
            ev["_paced_meters"] += meters

        # 週は ISO 週（月曜始まり）の年と週番号で区切る
        iso_year, iso_week, _ = day.isocalendar()
        key = f"{iso_year:04d}-W{iso_week:02d}"
        wk = by_week.setdefault(key, {"minutes": 0.0, "meters": 0.0})
        wk["minutes"] += minutes
        if meters is not None:
            wk["meters"] += meters

    event_out = {}
    for event in sorted(by_event):
        ev = by_event[event]
        if ev["_paced_meters"] > 0:
            # 時間（分）÷ 距離（m）× 100 で、100m あたりの分
            pace = ev["_paced_minutes"] * 100 / ev["_paced_meters"]
            pace = _round1(pace)
        else:
            pace = None
        event_out[event] = {
            "minutes": ev["minutes"],
            "meters": ev["meters"],
            "pace_min_per_100m": pace,
        }

    week_out = {key: by_week[key] for key in sorted(by_week)}
    return {"by_event": event_out, "by_week": week_out}
