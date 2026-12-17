# 判断: 秘密文字列は先頭 4 文字だけを残す。4 文字以下は先頭を残すと全体が見えるため、全て伏せる。空は意味のない入力として ValueError にする。


# {"責務": "秘密文字列を表示用に伏せる", "処理": "5 文字以上なら先頭 4 文字に「****」を付け、4 文字以下なら「****」だけを返す", "引数": {"secret": "伏せる対象の秘密文字列（空でない str）"}, "戻り値": "伏せた表示用の str", "エラー": {"TypeError": "secret が str でない（bool を含む）", "ValueError": "secret が空文字列"}}
def mask_secret(secret: str) -> str:
    # 型を先に確認する
    if isinstance(secret, bool) or not isinstance(secret, str):
        raise TypeError("secret は str で指定してください")
    # 空文字列は伏せる対象が無いため拒否する
    if secret == "":
        raise ValueError("secret は空にできません")
    # 4 文字を超えるときだけ先頭 4 文字を残す
    if len(secret) > 4:
        return secret[:4] + "****"
    return "****"
