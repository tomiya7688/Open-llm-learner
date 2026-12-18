# 判断: 時間帯は半開区間 [開始, 終了) とし、終了時刻ちょうどは停止時間帯に含めない。開始が終了より大きい場合は日をまたぐ時間帯として扱う。開始と終了が同じ時刻は時間帯として成立しないため ValueError にする。


# {"責務": "現在時刻が学習の停止時間帯に入っているかを確認する", "処理": "開始・終了・現在時刻の型と範囲を確認し、開始が終了より小さければ開始以上終了未満、大きければ開始以上または終了未満を停止時間帯と判定する", "引数": {"start": "停止時間帯の開始時刻。0〜23 の int", "end": "停止時間帯の終了時刻。0〜23 の int（この時刻は含まない）", "now": "現在時刻。0〜23 の int"}, "戻り値": "{\"ok\": 停止時間帯に入っていなければ True, \"problems\": 問題の一覧}", "エラー": {"TypeError": "いずれかが int でない（bool を含む）", "ValueError": "いずれかが 0〜23 の範囲外、または開始と終了が同じ"}}
def neo_sleep_window_check(start: int, end: int, now: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("start", start), ("end", end), ("now", now)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 範囲と時間帯の成立を確認する
    for name, value in (("start", start), ("end", end), ("now", now)):
        if not 0 <= value <= 23:
            raise ValueError(f"{name} は 0〜23 で指定してください")
    if start == end:
        raise ValueError("開始と終了が同じ時刻です")
    # 日をまたぐ時間帯かどうかで判定式を分ける
    if start < end:
        in_window = start <= now < end
    else:
        in_window = now >= start or now < end
    problems = []
    if in_window:
        problems.append("停止時間帯")
    return {"ok": not problems, "problems": problems}
