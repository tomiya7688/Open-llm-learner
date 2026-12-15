# 学習時間の見積もり（時間帯の枠の中で学習が終わるかを確かめる）（U3005）
# {"責務":{"module":"一ステップの時間・総ステップ数・一日の時間帯から、必要な秒と日数を見積もる"},
#  "処理":["入力の数と時刻の形を確かめる","時間帯を分に直し、重なりを合わせて枠の合計秒を求める","必要な秒を枠で割って日数を切り上げ、一日で終わるかを判定する"],
#  "引数":{"seconds_per_step":"一ステップの時間（秒、正の有限の数）","total_steps":"総ステップ数（1 以上の整数）","windows":"（開始時刻, 終了時刻）の列。時刻は HH:MM"},
#  "戻り値":{"estimate":"required_seconds・window_seconds・days・fits_in_one_day を持つ辞書"},
#  "副作用":{},"エラー":{"ValueError":"一ステップの時間が正の有限の数でない、ステップ数が 1 以上の整数でない、時刻の形が違う、終了が開始以前、0 時から 24 時の外、時間帯が無い"}}
import math
import re
from fractions import Fraction

# 時刻の形（HH:MM）。文字列全体が一致する必要がある
_TIME_PATTERN = re.compile(r"([0-9]{2}):([0-9]{2})")


# {"責務":{"_check_seconds_per_step":"一ステップの時間が正の有限の数かを確かめ、正確な分数で返す"},
#  "引数":{"value":"一ステップの時間（秒）"},"戻り値":{"seconds":"Fraction で表した一ステップの秒"},
#  "エラー":{"ValueError":"数でない（bool を含む）、正でない、有限でない"}}
def _check_seconds_per_step(value):
    # bool は数として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("一ステップの時間は数である必要があります")
    # 浮動小数の無限大と NaN を拒否する（整数は常に有限）
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("一ステップの時間は有限の数である必要があります")
    if value <= 0:
        raise ValueError("一ステップの時間は正の数である必要があります")
    return Fraction(value)


# {"責務":{"_check_total_steps":"総ステップ数が 1 以上の整数かを確かめる"},
#  "引数":{"value":"総ステップ数"},"戻り値":{"steps":"確かめた総ステップ数"},
#  "エラー":{"ValueError":"整数でない（bool を含む）、1 未満"}}
def _check_total_steps(value):
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("ステップ数は整数である必要があります")
    if value < 1:
        raise ValueError("ステップ数は 1 以上である必要があります")
    return value


# {"責務":{"_parse_clock":"HH:MM の時刻を、0 時からの分数に直す"},
#  "引数":{"text":"HH:MM 形式の時刻の文字列"},"戻り値":{"minutes":"0 時からの分数（0 から 1440）"},
#  "エラー":{"ValueError":"文字列でない、形が違う、分が 0 から 59 の外、0 時から 24 時の外"}}
def _parse_clock(text):
    # 文字列でなければ拒否する
    if not isinstance(text, str):
        raise ValueError("時刻は HH:MM 形式の文字列である必要があります")
    m = _TIME_PATTERN.fullmatch(text)
    if m is None:
        raise ValueError("時刻の形が HH:MM ではありません")
    hour, minute = int(m.group(1)), int(m.group(2))
    if minute > 59:
        raise ValueError("分は 0 から 59 の範囲である必要があります")
    # 24 時は 24:00 だけを認める（一日の終わり）
    if hour > 24 or (hour == 24 and minute != 0):
        raise ValueError("時刻は 0 時から 24 時の範囲である必要があります")
    return hour * 60 + minute


# {"責務":{"_parse_window":"（開始時刻, 終了時刻）の一つの時間帯を分数の組に直す"},
#  "引数":{"window":"（開始時刻, 終了時刻）の二つ組"},"戻り値":{"span":"（開始の分, 終了の分）の組"},
#  "エラー":{"ValueError":"二つ組でない、時刻の形が違う、終了が開始以前"}}
def _parse_window(window):
    # 文字列は二つ組として扱わない
    if isinstance(window, (str, bytes)):
        raise ValueError("時間帯は（開始, 終了）の二つ組である必要があります")
    try:
        start_text, end_text = window
    except (TypeError, ValueError) as exc:
        raise ValueError("時間帯は（開始, 終了）の二つ組である必要があります") from exc
    start = _parse_clock(start_text)
    end = _parse_clock(end_text)
    if end <= start:
        raise ValueError("終了は開始より後である必要があります")
    return (start, end)


# {"責務":{"_merge_spans":"重なる、または接する時間帯を一つにまとめる"},
#  "処理":["開始の早い順に並べる","前の時間帯と重なるか接するなら終了を伸ばす","そうでなければ新しい時間帯として追加する"],
#  "引数":{"spans":"（開始の分, 終了の分）の列"},"戻り値":{"merged":"重ならない（開始の分, 終了の分）の列"}}
def _merge_spans(spans):
    merged = []
    for start, end in sorted(spans):
        # 直前の時間帯と重なる、または接する場合は終了を伸ばす（二重に数えない）
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [(s, e) for s, e in merged]


# {"責務":{"estimate_train_time":"学習に必要な秒と、一日の時間帯の枠で何日かかるかを見積もる"},
#  "処理":["一ステップの時間・総ステップ数・時間帯の列を確かめる","時間帯を分に直し、重なりを合わせて枠の合計秒を求める","必要な秒を分数で求め、枠で割って日数を切り上げる","必要な秒が枠の合計以下なら一日で終わると判定する"],
#  "引数":{"seconds_per_step":"一ステップの時間（秒、正の有限の数）","total_steps":"総ステップ数（1 以上の整数）","windows":"（開始時刻, 終了時刻）の列。時刻は HH:MM、0 時から 24 時の範囲、終了は開始より後"},
#  "戻り値":{"estimate":"required_seconds（必要な秒）、window_seconds（枠の合計秒）、days（かかる日数、切り上げ）、fits_in_one_day（一日で終わるか）を持つ辞書"},
#  "副作用":{},
#  "エラー":{"ValueError":"一ステップの時間が正の有限の数でない、ステップ数が 1 以上の整数でない、時刻の形が違う、終了が開始以前、0 時から 24 時の外、時間帯が一つも無い"},
#  "補足":["一日ごとに同じ時間帯が使えると仮定する","重なる時間帯は一つにまとめ、枠の秒を二重に数えない","必要な秒は分数で計算し、日数の切り上げを誤差なく行う"]}
def estimate_train_time(seconds_per_step, total_steps, windows):
    # 入力の数を確かめる
    step = _check_seconds_per_step(seconds_per_step)
    steps = _check_total_steps(total_steps)

    # 時間帯の列を確かめる（文字列や反復できない値は拒否する）
    if isinstance(windows, (str, bytes)):
        raise ValueError("時間帯の列は配列である必要があります")
    try:
        items = list(windows)
    except TypeError as exc:
        raise ValueError("時間帯の列は配列である必要があります") from exc
    if not items:
        raise ValueError("時間帯が一つも無いため見積もれません")
    spans = _merge_spans([_parse_window(w) for w in items])

    # 枠の合計秒（分を秒に直す）
    window_seconds = sum(end - start for start, end in spans) * 60

    # 必要な秒は分数で求め、枠で割って日数を切り上げる
    required = step * steps
    days = math.ceil(required / window_seconds)

    return {
        "required_seconds": float(required),
        "window_seconds": window_seconds,
        "days": days,
        "fits_in_one_day": required <= window_seconds,
    }
