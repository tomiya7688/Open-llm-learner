# 判断: 文の終わりは 。.!?！？ の 6 種類の文字で数える。半角と全角の両方を同じ扱いにし、型違いは TypeError とする。

# 文の区切りとみなす文字の集合
_SENTENCE_END_CHARS = frozenset("。.!?！？")


# {"責務": "文字列の文の数を日本語の表示文字列にする", "処理": "text の中で句点などの文末記号（。.!?！？）の出現数を数え、「N 文」の形の文字列にする", "引数": {"text": "数える文字列。str"}, "戻り値": "「N 文」の形式の文字列", "エラー": {"TypeError": "text が str でない"}}
def sentence_count_text_u8524(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 文末記号の出現数を数える
    count = sum(1 for ch in text if ch in _SENTENCE_END_CHARS)
    return f"{count} 文"
