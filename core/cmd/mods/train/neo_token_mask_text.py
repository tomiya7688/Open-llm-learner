# 判断: 末尾 4 文字だけを残し、それより前は伏せる。4 文字以下は全部伏せ、空文字は ValueError とする。


# {"責務": "トークン文字列を末尾 4 文字だけ見える伏せ字にする", "処理": "末尾 4 文字を残し、それより前の文字をすべて「*」に置き換える。4 文字以下は全て「*」にする", "引数": {"token": "伏せるトークン文字列。空でない str"}, "戻り値": "伏せ字の str。長さは元の文字列と同じ", "エラー": {"TypeError": "token が str でない", "ValueError": "token が空文字"}}
def neo_token_mask_text(token: str) -> str:
    # 型を先に確認する（bool や bytes は文字列として扱わない）
    if not isinstance(token, str):
        raise TypeError("token は str で指定してください")
    # 空文字は伏せる対象も残す対象もないので拒否する
    if token == "":
        raise ValueError("token は空でない必要があります")
    # 4 文字以下は末尾を残す余地がないので全部伏せる
    if len(token) <= 4:
        return "*" * len(token)
    # 先頭側を「*」にし、末尾 4 文字はそのまま残す
    return "*" * (len(token) - 4) + token[-4:]
