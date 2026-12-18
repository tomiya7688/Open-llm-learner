# 判断: 純粋関数。副作用なし。


# {"責務": "文脈の長さが上限以下かを判定する", "処理": "ctx_len が limit 以下なら ok、超えたら problems に「文脈が上限超過」を入れる", "引数": {"ctx_len": "文脈の長さ。1 以上の int", "limit": "上限。1 以上の int"}, "戻り値": "ok と problems を持つ辞書。problems は list", "エラー": {"TypeError": "int でない（bool を含む）", "ValueError": "1 未満"}}
def neo_context_len_check(ctx_len: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(ctx_len, bool) or not isinstance(ctx_len, int):
        raise TypeError("ctx_len は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if ctx_len < 1:
        raise ValueError("ctx_len は 1 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok とする
    if ctx_len <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文脈が上限超過"]}
