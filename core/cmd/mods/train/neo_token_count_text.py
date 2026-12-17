# 判断: トークン数は 0 も有効な値として「0 トークン」と表示する。負は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "トークン数を「12,345 トークン」の 3 桁区切りの文字列にする", "処理": "型と範囲を確かめ、3 桁ごとに「,」を入れて「トークン」を付ける", "引数": {"count": "トークン数（int、0 以上）"}, "戻り値": "表示用の文字列（例: 12,345 トークン）", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_token_count_text(count: int) -> str:
    # bool は int の一種だがトークン数としては扱わない
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 書式指定の「,」で 3 桁区切りにする
    return f"{count:,} トークン"
