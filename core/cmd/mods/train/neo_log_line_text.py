# 判断: 時刻と文は空を許さず、レベルは許容判定をせずそのまま載せる（許容値の検査は neo_log_level_check の責務）。
# {"責務": "ログ 1 行を「[時刻] レベル 文」の形にする", "処理": "3 つの引数が str であることと、時刻と文が空でないことを確かめ、角括弧の時刻・レベル・文を空白で連結する", "引数": {"time": "時刻の文字列。空でない str", "level": "ログレベルの文字列。str", "message": "ログの文。空でない str"}, "戻り値": "1 行のログ文字列", "エラー": {"TypeError": "いずれかの引数が str でない", "ValueError": "time または message が空または空白のみ"}}
def neo_log_line_text(time: str, level: str, message: str) -> str:
    # 型を先に確認する
    if not all(isinstance(v, str) for v in (time, level, message)):
        raise TypeError("time, level, message は str で指定してください")
    # 空の時刻や空の文はログとして意味がないため拒否する
    if time.strip() == "" or message.strip() == "":
        raise ValueError("time と message は空にできません")
    # 角括弧の時刻、レベル、文の順に空白で連結する
    return f"[{time}] {level} {message}"
