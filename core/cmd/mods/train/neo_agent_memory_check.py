# 判断: 件数と上限は int のみ受け付け、bool は数値として扱わない。件数が負、上限が 1 未満の範囲外は ValueError とし、上限超過は problems で返す。


# {"責務": "エージェントの記憶の保存件数が上限以下かを確認する", "処理": "件数と上限の型と範囲を確認し、件数が上限以下なら ok、超えていれば problems に「記憶の上限を超えた」を入れて返す", "引数": {"count": "保存件数。0 以上の int", "limit": "上限件数。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "count または limit が int でない（bool を含む）", "ValueError": "count が負、または limit が 1 未満"}}
def neo_agent_memory_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えたら問題として返す
    if count <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["記憶の上限を超えた"]}
