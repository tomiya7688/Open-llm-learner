# 判断: 文脈長は 1 以上の整数のみ有効とする。0 以下は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "文脈長を「2,048 トークン」の 3 桁区切りの文字列にする", "処理": "型と範囲を確かめ、3 桁ごとに「,」を入れて「トークン」を付ける", "引数": {"length": "文脈長（int、1 以上）"}, "戻り値": "表示用の文字列（例: 2,048 トークン）", "エラー": {"TypeError": "length が int でない（bool を含む）", "ValueError": "length が 0 以下"}}
def neo_context_len_text(length: int) -> str:
    # bool は int の一種だが文脈長としては扱わない
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    if length < 1:
        raise ValueError("length は 1 以上である必要があります")
    # 書式指定の「,」で 3 桁区切りにする
    return f"{length:,} トークン"
