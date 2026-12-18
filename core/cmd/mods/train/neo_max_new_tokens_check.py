# 判断: 生成する最大トークン数と上限は int 1 以上のみ受け付ける。上限超過は ValueError ではなく problems に載せる。0 以下は仕様外の値として ValueError にする。bool は整数として扱わない。


# {"責務": "生成する最大トークン数が上限以下かを確認する", "処理": "型と下限（1 以上）を確認し、生成長が上限以下なら ok、超えたら problems に「生成長が上限超過」を入れて返す", "引数": {"max_new_tokens": "生成する最大トークン数。int の 1 以上", "limit": "上限のトークン数。int の 1 以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "どちらかが 1 未満"}}
def neo_max_new_tokens_check(max_new_tokens: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(max_new_tokens, bool) or not isinstance(max_new_tokens, int):
        raise TypeError("max_new_tokens は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if max_new_tokens < 1:
        raise ValueError("max_new_tokens は 1 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    if max_new_tokens > limit:
        return {"ok": False, "problems": ["生成長が上限超過"]}
    return {"ok": True, "problems": []}
