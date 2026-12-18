# 判断: 純粋関数。副作用なし。生成の上限が上限以下なら ok。超えたら問題を 1 件返す。


# {"責務": "生成の上限トークン数が許す上限以下かを確認する", "処理": "両引数の型と下限（1 以上）を確認し、生成の上限が上限以下なら ok、超えたら「生成の上限が大きすぎる」を problems に入れる", "引数": {"max_tokens": "生成の上限（int、1 以上）", "limit": "上限（int、1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "どちらかが 1 未満"}}
def neo_chat_max_tokens_check(max_tokens: int, limit: int) -> dict:
    # 両方の型を先に確認する（bool は int として扱わない）
    for name, value in (("max_tokens", max_tokens), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    if max_tokens < 1:
        raise ValueError("max_tokens は 1 以上で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    if max_tokens <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["生成の上限が大きすぎる"]}
