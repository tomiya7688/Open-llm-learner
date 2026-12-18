# 判断: 時刻は 2 桁の HH:00 にそろえ、日をまたぐ時間帯も開始・終了の順のまま表示する。開始と終了が同じでも範囲内なら正常な表示として扱う。


# {"責務": "充電時間帯を日本語の表示用文字列にする", "処理": "開始と終了の型と範囲を確認し、「HH:00〜HH:00」の形式で返す", "引数": {"start": "時間帯の開始時刻。0〜23 の int", "end": "時間帯の終了時刻。0〜23 の int"}, "戻り値": "「HH:00〜HH:00」形式の文字列", "エラー": {"TypeError": "start または end が int でない（bool を含む）", "ValueError": "start または end が 0〜23 の範囲外"}}
def neo_charge_window_text(start: int, end: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 範囲を確認する
    for name, value in (("start", start), ("end", end)):
        if not 0 <= value <= 23:
            raise ValueError(f"{name} は 0〜23 で指定してください")
    # 2 桁の時刻にそろえて表示する
    return f"{start:02d}:00〜{end:02d}:00"
