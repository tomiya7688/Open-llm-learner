# 判断: 純粋関数。副作用なし。


# {"責務": "生成の長さが上限以下かを判定する", "処理": "gen_len が limit 以下なら ok、超えたら problems に「生成長が上限超過」を入れる", "引数": {"gen_len": "生成の長さ。1 以上の int", "limit": "上限。1 以上の int"}, "戻り値": "ok と problems を持つ辞書。problems は list", "エラー": {"TypeError": "int でない（bool を含む）", "ValueError": "1 未満"}}
def neo_generate_length_check(gen_len: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(gen_len, bool) or not isinstance(gen_len, int):
        raise TypeError("gen_len は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if gen_len < 1:
        raise ValueError("gen_len は 1 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok とする
    if gen_len <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["生成長が上限超過"]}
