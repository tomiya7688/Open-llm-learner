# 判断: 0 は有効な値として「≈ 0 トークン」と表示する。負の値は ValueError、bool を含む int 以外は TypeError とする。


# {"責務": "トークン数を読みやすい日本語の表示にする", "処理": "tokens の型と範囲を確かめ、3 桁ごとに「,」を入れて「≈ 1,200 トークン」の形にする", "引数": {"tokens": "トークン数。0 以上の int（bool は不可）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "tokens が int でない（bool を含む）", "ValueError": "tokens が負の値"}}
def token_bubble_text(tokens: int) -> str:
    # bool は int の一種なので、先に除外しないと True が 1 として表示されてしまう
    if isinstance(tokens, bool) or not isinstance(tokens, int):
        raise TypeError("tokens は int で指定してください")
    # トークン数は数えた結果なので、負の値は呼び出し側の誤りとして止める
    if tokens < 0:
        raise ValueError("tokens は 0 以上である必要があります")
    # 0 は「トークンなし」を示す正当な値なので、特別扱いせず同じ形式で表示する
    # 桁区切りは書式指定の「,」に任せ、手作業の文字列操作を避ける
    return f"≈ {tokens:,} トークン"
