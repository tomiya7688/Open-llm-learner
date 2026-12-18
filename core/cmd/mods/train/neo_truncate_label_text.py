# 判断: 上限を超えた文字列は先頭の上限文字に「…」を付ける。上限以下はそのまま返す。上限は bool を含まない 1 以上の int とする。
# {"責務": "文字列を上限文字数で切り詰め、超えた場合だけ末尾に「…」を付ける", "処理": "文字列と上限の型を確認し、文字数が上限以下ならそのまま返し、超える場合は先頭の上限文字に「…」を付けて返す", "引数": {"text": "対象の文字列（str）", "limit": "上限の文字数。1 以上の int（bool は不可）"}, "戻り値": "切り詰めた文字列、または元の文字列", "エラー": {"TypeError": "text が str でない、または limit が int でない（bool を含む）", "ValueError": "limit が 1 未満である"}}
def truncate_label_text(text, limit):
    # 型を先に確認する（bool は int として扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 上限は 1 以上にする
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下ならそのまま返す
    if len(text) <= limit:
        return text
    # 超えた場合は先頭の上限文字に「…」を付ける
    return text[:limit] + "…"
