# 判断: 時刻は 0〜23 の int が必須。範囲外と同時刻は例外にせず problems に入れて ok を False にする。開始が終了より大きい時だけ crosses_midnight を True にする。型違い（bool を含む）は TypeError とする。
# {"責務": "開始時刻と終了時刻の時間帯が有効かを検査する", "処理": "型を確認し、各時刻の範囲と同時刻を調べて problems を集める。両方が範囲内の時だけ大小を比べて日付またぎを判定する", "引数": {"start_hour": "開始時刻。0〜23 の int", "end_hour": "終了時刻。0〜23 の int"}, "戻り値": "ok（問題が無い時 True）、problems（日本語の問題文のリスト）、crosses_midnight（日付をまたぐ時 True）を持つ dict", "エラー": {"TypeError": "start_hour または end_hour が int でない（bool を含む）"}}
def window_range_check(start_hour: int, end_hour: int) -> dict:
    # 型を先に確認する。bool の True を 1 時として通さないため
    if isinstance(start_hour, bool) or not isinstance(start_hour, int):
        raise TypeError("start_hour は int で指定してください")
    if isinstance(end_hour, bool) or not isinstance(end_hour, int):
        raise TypeError("end_hour は int で指定してください")
    problems = []
    # 範囲内かどうかを先に記録する。範囲外の値同士を比べても意味がないため
    start_ok = 0 <= start_hour <= 23
    end_ok = 0 <= end_hour <= 23
    if not start_ok:
        problems.append("開始時刻は 0 以上 23 以下で指定してください")
    if not end_ok:
        problems.append("終了時刻は 0 以上 23 以下で指定してください")
    # 日付またぎは、両方が範囲内の時だけ判定する
    crosses_midnight = False
    if start_ok and end_ok:
        # 開始と終了が同じ時刻だと時間帯の長さが決まらないため、問題として扱う
        if start_hour == end_hour:
            problems.append("開始時刻と終了時刻が同じです")
        # 開始が終了より大きい時は、終了が翌日の時刻を指すので日付をまたぐ
        elif start_hour > end_hour:
            crosses_midnight = True
    # 問題が 1 つも無い時だけ ok にする
    return {"ok": not problems, "problems": problems, "crosses_midnight": crosses_midnight}
