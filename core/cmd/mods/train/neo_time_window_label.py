# 判断: 時刻は 0〜23 の整数に限り、分は常に 00 として「HH:00」の形に揃える。bool は整数として扱わず TypeError にする。
# {"責務": "開始時と終了時を時間帯の表示文字列にする", "処理": "両方を型と範囲で検査し、\"02:00〜06:00\" の形に整形する", "引数": {"start": "開始時。0〜23 の int", "end": "終了時。0〜23 の int"}, "戻り値": "時間帯の表示文字列", "エラー": {"TypeError": "start または end が int でない（bool を含む）", "ValueError": "start または end が 0〜23 の範囲外"}}


def neo_time_window_label(start: int, end: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(start, bool) or not isinstance(start, int):
        raise TypeError("start は int で指定してください")
    if isinstance(end, bool) or not isinstance(end, int):
        raise TypeError("end は int で指定してください")
    # 範囲を確認する
    if not 0 <= start <= 23 or not 0 <= end <= 23:
        raise ValueError("時刻は 0〜23 の範囲で指定してください")
    return f"{start:02d}:00〜{end:02d}:00"
