# 判断: 純粋関数。副作用なし。


# {"責務":"編集前後の字数の差を表示用の文にする","処理":"後から前を引き、正なら「+N 字」、負なら「-N 字」、0 なら「変更なし」にする","引数":"before は元の字数（int、0 以上）、after は編集後の字数（int、0 以上）","戻り値":"差の表示文（str）","エラー":"int 以外は TypeError、bool も TypeError、負の字数は ValueError"}
def neo_chat_edit_diff_text(before: int, after: int) -> str:
    # bool は int の一種だが、字数として扱うと誤りになるため型エラーにする
    if isinstance(before, bool) or isinstance(after, bool):
        raise TypeError("字数は bool 以外の int で指定してください")
    if not isinstance(before, int) or not isinstance(after, int):
        raise TypeError("字数は int で指定してください")
    if before < 0 or after < 0:
        raise ValueError("字数は 0 以上で指定してください")
    diff = after - before
    if diff > 0:
        return f"+{diff} 字"
    if diff < 0:
        return f"-{-diff} 字"
    return "変更なし"
