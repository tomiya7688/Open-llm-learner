# 判断: 純粋関数。副作用なし。

# メッセージ番号の最小値
_MESSAGE_ID_MIN = 1
# メッセージ番号の最大値（6 桁で表せる上限）
_MESSAGE_ID_MAX = 999999


# {"責務": "メッセージ番号が 1 以上 999999 以下かを確かめる", "処理": "number が int（bool を除く）か確かめ、範囲内なら ok、範囲外なら problems に理由を入れる", "引数": {"number": "メッセージ番号の int"}, "戻り値": "ok（bool）と problems（str の list）を持つ dict", "エラー": {"TypeError": "number が int でない（bool を含む）"}}
def neo_chat_message_id_check(number: int) -> dict:
    # 型を先に確認する（bool は int として扱わず拒否する）
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number は int で指定してください")
    # 範囲内なら問題なし、範囲外なら理由を一つ入れる
    if _MESSAGE_ID_MIN <= number <= _MESSAGE_ID_MAX:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["メッセージ番号は 1 以上 999999 以下である必要があります"]}
