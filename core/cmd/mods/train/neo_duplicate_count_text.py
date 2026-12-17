# 判断: 空のリストは 0 件で「重複なし」とする。比較は完全一致（大文字小文字・空白も区別する）。要素に str 以外が 1 つでもあれば TypeError。
# {"責務": "文字列リストの重複件数を数えて表示用の文字列にする", "処理": "2 件目以降の重複を数え、0 件は「重複なし」、それ以外は「重複 2 件」の形で返す", "引数": {"items": "文字列のリスト（tuple も可）"}, "戻り値": "count（重複の件数）と text（表示文字列）を持つ dict", "エラー": {"TypeError": "items がリストでない、または要素に str 以外が含まれる"}}
def duplicate_count_text(items: list) -> dict:
    # 外側の型を先に確認する（文字列を渡された時に 1 文字ずつ数えてしまうのを防ぐ）
    if not isinstance(items, (list, tuple)):
        raise TypeError("items は list で指定してください")
    # 要素を 1 つずつ確認し、どの位置が悪いかを例外メッセージに残す
    for index, item in enumerate(items):
        if not isinstance(item, str):
            raise TypeError(f"items[{index}] は str で指定してください")
    # 1 件目は重複ではないため、全体数から一意な値の数を引くと「2 件目以降の数」になる
    count = len(items) - len(set(items))
    # 0 件は「重複 0 件」ではなく「重複なし」と読める形にする
    if count == 0:
        text = "重複なし"
    else:
        text = f"重複 {count} 件"
    return {"count": count, "text": text}
