# 判断: 純粋関数。副作用なし。


# {"責務": "中止の状態を表示用の文にする", "処理": "bool を確かめ、True は「中止した」、False は「続行中」にする", "引数": {"cancelled": "中止されたかどうか（bool）"}, "戻り値": "状態の文字列（str）", "エラー": {"TypeError": "bool 以外"}}
def neo_chat_cancel_text(cancelled: bool) -> str:
    # bool 以外（int の 1 や 0 を含む）は、状態として扱わず型エラーにする
    if not isinstance(cancelled, bool):
        raise TypeError("cancelled は bool で指定してください")
    return "中止した" if cancelled else "続行中"
