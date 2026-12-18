# 判断: 曜日は 0 を月曜とし、範囲外は ValueError とする。bool は int の派生型だが数値として扱わず TypeError にする。
WEEKDAY_LABELS = ("月", "火", "水", "木", "金", "土", "日")


# {"責務": "曜日番号を日本語の曜日の一文字にする", "処理": "0〜6 の int を WEEKDAY_LABELS の位置で引く", "引数": {"weekday": "曜日番号の int。0 が月曜、6 が日曜"}, "戻り値": "「月」〜「日」の一文字の str", "エラー": {"TypeError": "weekday が int でない、または bool", "ValueError": "weekday が 0〜6 の範囲外"}}
def neo_weekday_label_text(weekday: int) -> str:
    # bool は int として扱わないため先に拒否する
    if isinstance(weekday, bool) or not isinstance(weekday, int):
        raise TypeError("weekday は int で指定してください")
    # 0〜6 以外は曜日として扱えない
    if weekday < 0 or weekday > 6:
        raise ValueError("weekday は 0 から 6 の範囲で指定してください")
    # 0 が月曜なので、そのまま添字に使う
    return WEEKDAY_LABELS[weekday]
