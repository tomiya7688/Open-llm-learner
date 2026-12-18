# 判断: 純粋関数。副作用なし。

# 未読の数の上限（これを超えると表示できない）
_UNREAD_MAX = 999
# 未読の数の下限
_UNREAD_MIN = 0


# {"責務": "未読の数が 0 以上 999 以下かを確かめる", "処理": "count が int（bool を除く）か確かめ、範囲内なら ok、範囲外なら problems に理由を入れる", "引数": {"count": "未読の数の int"}, "戻り値": "ok（bool）と problems（str の list）を持つ dict", "エラー": {"TypeError": "count が int でない（bool を含む）"}}
def neo_chat_unread_count_check(count: int) -> dict:
    # 型を先に確認する（bool は int として扱わず拒否する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲内なら問題なし、範囲外なら理由を一つ入れる
    if _UNREAD_MIN <= count <= _UNREAD_MAX:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未読の数は 0 以上 999 以下である必要があります"]}
