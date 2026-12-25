"""警備の交代の時刻の計算（P938）。

開始と終了の時刻（0時からの分、0〜1439）の列から、勤務の長さと重なりを求める。
日をまたぐ勤務（終了が開始以下）は、開始から24時間の終わりまでと、0時から終了までの2区間として扱う。
外部への接続はせず、入力と出力だけで決まる純粋な関数だけを持つ。
"""

# 1日の分数（0時から翌0時まで）。
MINUTES_PER_DAY = 1440

# {"責務":"勤務の入力列を検証し、不正な入力を例外にする","処理":["列が list か確かめ、違えば TypeError","空の列は ValueError","各要素が dict か確かめ、違えば TypeError","name・start・end の有無、型、範囲、空の名前を確かめ、違えば ValueError"],"引数":{"shifts":"勤務の dict の list"},"戻り値":"なし（検証に通った時は何も返さない）","エラー":"TypeError: list でない、または要素が dict でない / ValueError: 空の列、キーの欠落、型不正、範囲外、空の名前"}
def _validate_shifts(shifts):
    # 入力の列を一通り検証する。
    if not isinstance(shifts, list):
        raise TypeError("shifts は list でなければなりません")
    if len(shifts) == 0:
        raise ValueError("shifts が空です。勤務を1件以上指定してください")
    for index, shift in enumerate(shifts):
        if not isinstance(shift, dict):
            raise TypeError(f"shifts[{index}] は dict でなければなりません")
        for key in ("name", "start", "end"):
            if key not in shift:
                raise ValueError(f"shifts[{index}] に '{key}' がありません")
        name = shift["name"]
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError(f"shifts[{index}] の name が空、または文字列ではありません")
        for key in ("start", "end"):
            value = shift[key]
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"shifts[{index}] の {key} は整数でなければなりません")
            if value < 0 or value >= MINUTES_PER_DAY:
                raise ValueError(f"shifts[{index}] の {key} は 0 から 1439 の範囲でなければなりません")


# {"責務":"日をまたぐ勤務を含め、勤務ごとの長さ（分）を求める","処理":["列を検証する","終了が開始より大きい時は end - start を、以下の時は end - start + 1440 を長さとする","入力と同じ順に name と minutes の組を作る"],"引数":{"shifts":"勤務の dict の list（name・start・end、分、0〜1439）"},"戻り値":"[{\"name\": str, \"minutes\": int}] の list（入力と同じ順）","エラー":"TypeError・ValueError（_validate_shifts と同じ条件）"}
def shift_lengths(shifts):
    # 各勤務の長さを、入力の順に返す。
    _validate_shifts(shifts)
    result = []
    for shift in shifts:
        start = shift["start"]
        end = shift["end"]
        # 終了が開始以下なら日をまたぐので、1日分を足して長さを求める。
        if end <= start:
            minutes = end - start + MINUTES_PER_DAY
        else:
            minutes = end - start
        result.append({"name": shift["name"], "minutes": minutes})
    return result


# {"責務":"日をまたぐ勤務を含め、時間が重なる勤務の組と重なった分数を求める","処理":["列を検証する","各勤務を 0時基準の区間（日またぎは [start,1440) と [0,end)）に分ける","全ての組（入力の順で i < j）について区間の共通部分の分数を合計する","分数が1以上の組だけを返す"],"引数":{"shifts":"勤務の dict の list（name・start・end、分、0〜1439）"},"戻り値":"[{\"a\": str, \"b\": str, \"minutes\": int}] の list（重なりの分数が1以上の組のみ、入力の順）","エラー":"TypeError・ValueError（_validate_shifts と同じ条件）"}
def find_overlaps(shifts):
    # 重なりのある勤務の組を、入力の順に返す。
    _validate_shifts(shifts)
    pieces_list = [_pieces(shift) for shift in shifts]
    overlaps = []
    for i in range(len(shifts)):
        for j in range(i + 1, len(shifts)):
            minutes = _shared_minutes(pieces_list[i], pieces_list[j])
            if minutes > 0:
                overlaps.append({
                    "a": shifts[i]["name"],
                    "b": shifts[j]["name"],
                    "minutes": minutes,
                })
    return overlaps


# {"責務":"1件の勤務を、0時基準の半開区間の列に分ける","処理":["終了が開始以下なら [start,1440) と [0,end) の2区間を返す","そうでなければ [start,end) の1区間を返す"],"引数":{"shift":"検証済みの勤務の dict"},"戻り値":"[(開始, 終了)] の list（終了は含まない）","エラー":"なし（検証済みの入力を前提とする）"}
def _pieces(shift):
    # 日をまたぐ勤務を2区間に分ける。
    start = shift["start"]
    end = shift["end"]
    if end <= start:
        return [(start, MINUTES_PER_DAY), (0, end)]
    return [(start, end)]


# {"責務":"2つの区間の列の共通部分の分数を合計する","処理":["全ての区間の組について、共通部分の長さ（0以上）を求める","求めた長さを合計する"],"引数":{"pieces_a":"勤務Aの区間の list","pieces_b":"勤務Bの区間の list"},"戻り値":"共通の分数（int、0以上）","エラー":"なし"}
def _shared_minutes(pieces_a, pieces_b):
    # 区間どうしの重なりを足し合わせる。
    total = 0
    for a_start, a_end in pieces_a:
        for b_start, b_end in pieces_b:
            length = min(a_end, b_end) - max(a_start, b_start)
            if length > 0:
                total += length
    return total
