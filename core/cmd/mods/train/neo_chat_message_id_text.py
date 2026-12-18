# 判断: 純粋関数。副作用なし。

# メッセージ番号の最小値
_MESSAGE_ID_MIN = 1
# メッセージ番号の最大値（6 桁で表せる上限）
_MESSAGE_ID_MAX = 999999


# {"責務": "メッセージ番号を 6 桁の表示文字列にする", "処理": "number が int（bool を除く）で 1 以上 999999 以下なら、先頭に # を付け 0 埋めの 6 桁にする", "引数": {"number": "メッセージ番号の int（1 以上）"}, "戻り値": "「#000001」の形の str", "エラー": {"TypeError": "number が int でない（bool を含む）", "ValueError": "number が 1 未満、または 6 桁を超える"}}
def neo_chat_message_id_text(number: int) -> str:
    # 型を先に確認する（bool は int として扱わず拒否する）
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number は int で指定してください")
    # 表せる範囲の外は表示文字列を作らない
    if number < _MESSAGE_ID_MIN or number > _MESSAGE_ID_MAX:
        raise ValueError("number は 1 以上 999999 以下である必要があります")
    return "#" + str(number).zfill(6)
