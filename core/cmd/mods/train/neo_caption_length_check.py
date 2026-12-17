# 判断: 上限の 500 文字は含む。空文字は 0 文字として有効とする。型違い（bool を含む）は TypeError とする。
MAX_LENGTH = 500


# {"責務": "キャプションの文字数が 0 以上 500 文字以下かを確認する", "処理": "str 型を確認してから len で文字数を数え、上限以下なら ok を、超えていれば長すぎる旨の problems を返す", "引数": {"caption": "キャプションの文字列（str）"}, "戻り値": "ok と problems を持つ辞書", "エラー": {"TypeError": "caption が str でない（bool を含む）"}}
def caption_length_check(caption: str) -> dict:
    # 型を先に確認する（bool や数値は文字列として扱わない）
    if not isinstance(caption, str):
        raise TypeError("caption は str で指定してください")
    # 文字数が上限以下なら問題なしとする
    if len(caption) <= MAX_LENGTH:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["キャプションが長すぎる"]}
