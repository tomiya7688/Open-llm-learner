# 判断: 純粋関数。副作用なし。通知の文と重要さから「[重要さ] 文」を作る。


# 受け付ける重要さ
_VALID_LEVELS = ("info", "warn", "error")


# {"責務": "通知の文と重要さから表示用の 1 行を作る", "処理": "text と level の型を確認する。text は空（空白のみを含む）を拒否する。level は info・warn・error のいずれかに限る。条件を満たしたら「[level] text」を作る", "引数": {"text": "通知の文（str、空でない）", "level": "重要さ（str。info・warn・error のいずれか）"}, "戻り値": "「[重要さ] 文」の形式の文字列（str）", "エラー": {"TypeError": "text または level が str でない（bool を含む）", "ValueError": "text が空、または level が info・warn・error 以外"}}
def neo_notice_text_u9058(text: str, level: str) -> str:
    # 型を先に確認する（bool は str として扱わない）
    if isinstance(text, bool) or not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(level, bool) or not isinstance(level, str):
        raise TypeError("level は str で指定してください")
    # 空の通知は意味がないので拒否する
    if text.strip() == "":
        raise ValueError("text は空でない文にしてください")
    if level not in _VALID_LEVELS:
        raise ValueError("level は info・warn・error のいずれかにしてください")
    return f"[{level}] {text}"
