# 判断: 開始と終了が同じ時刻のときは時間帯が無いとみなして False にする。開始が終了より後は日をまたぐ時間帯として扱う。


# {"責務": "現在の時刻が静かな時間帯（夜間など）に入っているかを判定する", "処理": "開始と終了が同じなら False、開始が終了より前なら開始以上終了未満、開始が終了より後なら開始以上または終了未満として判定する", "引数": {"hour": "判定する時刻。0〜23 の int", "start": "時間帯の開始時刻。0〜23 の int", "end": "時間帯の終了時刻（この時刻は含まない）。0〜23 の int"}, "戻り値": "時間帯内なら True、そうでなければ False", "エラー": {"TypeError": "いずれかの引数が int でない、または bool", "ValueError": "いずれかの引数が 0〜23 の範囲外"}}
def neo_quiet_hours_check(hour: int, start: int, end: int) -> bool:
    # 3 つの引数の型を先に確認する（bool は int として扱わない）
    for name, value in (("hour", hour), ("start", start), ("end", end)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 3 つの引数が 0〜23 の範囲にあるか確認する
    for name, value in (("hour", hour), ("start", start), ("end", end)):
        if not 0 <= value <= 23:
            raise ValueError(f"{name} は 0 以上 23 以下である必要があります")
    # 開始と終了が同じなら時間帯は無いので False
    if start == end:
        return False
    # 日をまたがない時間帯は、開始以上かつ終了未満で判定する
    if start < end:
        return start <= hour < end
    # 日をまたぐ時間帯は、開始以上または終了未満で判定する
    return hour >= start or hour < end
