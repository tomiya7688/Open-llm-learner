# 判断: 文字数は len(text) で数える。上限超えは ValueError ではなく problems に理由を入れて返す。limit が 1 未満は ValueError とする。


# {"責務": "ツールチップ文の文字数が上限以下かを判定する", "処理": "text の文字数と limit を比べ、上限以下なら ok、超えたら problems に理由を入れて返す", "引数": {"text": "ツールチップ文（str）", "limit": "上限の文字数（int、1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "text が str でない、または limit が int でない（bool を含む）", "ValueError": "limit が 1 未満"}}
def neo_tooltip_len_check(text: str, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えたら理由を返す
    if len(text) <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ツールチップの文字数が上限を超えています"]}
