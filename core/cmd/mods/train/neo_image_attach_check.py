# 判断: 純粋関数。副作用なし。
# {"責務": "添付画像の枚数が上限以下かを判定し、超えていれば超過の問題を返す", "処理": "attach_count と limit の型と範囲を確認し、attach_count が limit 以下なら ok、超えていれば problems に「添付枚数が上限超過」を入れる", "引数": {"attach_count": "添付の枚数。0 以上の int", "limit": "上限の枚数。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": [...]} の dict", "エラー": {"TypeError": "attach_count または limit が int でない（bool を含む）", "ValueError": "attach_count が負、または limit が 1 未満"}}
def image_attach_check(attach_count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(attach_count, bool) or not isinstance(attach_count, int):
        raise TypeError("attach_count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if attach_count < 0:
        raise ValueError("attach_count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えていれば問題を記録する
    if attach_count <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["添付枚数が上限超過"]}
