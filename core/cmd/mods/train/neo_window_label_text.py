# 判断: 時刻は 2 桁ゼロ埋めの時で表し、分は常に 00 とする。範囲外の時刻は表示せず ValueError にする。


# {"責務": "時間帯の開始と終了を「HH:00〜HH:00」の表示文字列にする", "処理": "開始と終了の時を 2 桁ゼロ埋めし、分を 00 にして「〜」で連結する", "引数": {"start": "開始時刻。0〜23 の int（bool は不可）", "end": "終了時刻。0〜23 の int（bool は不可）"}, "戻り値": "例 「09:00〜17:00」の形式の文字列", "エラー": {"TypeError": "start または end が int でない、または bool", "ValueError": "start または end が 0〜23 の範囲外"}}
def neo_window_label_text(start: int, end: int) -> str:
    # 2 つの引数の型を先に確認する
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 時刻として表せる範囲か確認する
    for name, value in (("start", start), ("end", end)):
        if not 0 <= value <= 23:
            raise ValueError(f"{name} は 0 以上 23 以下である必要があります")
    # 時を 2 桁で整え、分は 00 として連結する
    return f"{start:02d}:00〜{end:02d}:00"
