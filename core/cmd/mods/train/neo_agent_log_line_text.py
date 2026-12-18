# 判断: 純粋関数。副作用なし。
# 記録の一行を「HH:MM:SS 文」の形にする（U9198）。時刻は一日の秒数で受け取る。
# {"責務":"一日の秒数と文から、時刻つきの記録の一行を作る","処理":"秒数を時・分・秒に分け、「HH:MM:SS 文」の形にする","引数":"seconds: その日の秒（int、0〜86399）、text: 記録する文（str、空でない）","戻り値":"「HH:MM:SS 文」の str","エラー":"TypeError: seconds が int でない、または bool、text が str でない場合。ValueError: seconds が範囲外、または text が空の場合"}

# 一日の秒数の上限（86400 秒は次の日なので含めない）
_DAY_SECONDS = 86400


# {"責務":"その日の秒数と文から、時刻つきの記録の一行を作る","処理":"型と範囲を検査し、時・分・秒を二桁にして文の前に付ける","引数":"seconds: その日の秒（int、0〜86399）、text: 記録する文（str、空でない）","戻り値":"「HH:MM:SS 文」の str","エラー":"TypeError: 型が違う、または bool の場合。ValueError: 範囲外、または空の文の場合"}
def neo_agent_log_line_text(seconds: int, text: str) -> str:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 値の範囲と空の文を確認する
    if seconds < 0 or seconds >= _DAY_SECONDS:
        raise ValueError("seconds は 0 以上 86399 以下である必要があります")
    if text.strip() == "":
        raise ValueError("text は空でない必要があります")
    # 秒数を時・分・秒に分けて二桁で並べる
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d} {text}"
