# 判断: 純粋関数。副作用なし。


# {"責務": "文脈の長さを「N トークン」の表示文字列にする", "処理": "tokens を 3 桁区切りの数字にし、「 トークン」を付ける", "引数": {"tokens": "文脈の長さ（トークン数）。1 以上の int"}, "戻り値": "「N トークン」形式の文字列（N は 3 桁区切り）", "エラー": {"TypeError": "int でない（bool を含む）", "ValueError": "1 未満"}}
def neo_context_len_text_u8984(tokens: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(tokens, bool) or not isinstance(tokens, int):
        raise TypeError("tokens は int で指定してください")
    # 値の範囲を確認する
    if tokens < 1:
        raise ValueError("tokens は 1 以上である必要があります")
    # 「,」区切りの 3 桁区切りにして単位を付ける
    return f"{tokens:,} トークン"
