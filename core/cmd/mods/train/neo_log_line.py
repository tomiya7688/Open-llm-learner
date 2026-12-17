# 判断: 時刻とメッセージは前後の空白を削らずそのまま使い、改行文字を含むものは時刻・メッセージとも拒否する。
# {"責務": "ログ1行の文字列を [時刻] メッセージ の形で作る", "処理": "時刻とメッセージの空と改行を検査し、角括弧付きの時刻と空白1つを挟んで結合する", "引数": {"time": "表示する時刻の文字列（例 10:00）", "message": "ログ本文（1行）"}, "戻り値": "[時刻] メッセージ の文字列", "エラー": "time または message が str でない場合は TypeError、空（空白のみを含む）または改行を含む場合は ValueError"}

# 1行に収めるため、改行とみなす文字の集合
_LINE_BREAKS = "\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029"


def log_line(time: str, message: str) -> str:
    # 型の検査を先に行う
    if not isinstance(time, str):
        raise TypeError("time は str である必要があります")
    if not isinstance(message, str):
        raise TypeError("message は str である必要があります")

    # 空と改行の検査。空白のみの値も空として扱う
    if time.strip() == "":
        raise ValueError("time は空にできません")
    if message.strip() == "":
        raise ValueError("message は空にできません")
    if any(ch in _LINE_BREAKS for ch in time) or any(ch in _LINE_BREAKS for ch in message):
        raise ValueError("改行を含む値は使えません")

    return f"[{time}] {message}"
