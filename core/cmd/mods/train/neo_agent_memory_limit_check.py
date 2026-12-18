# 判断: 純粋関数。副作用なし。


# {"責務":"エージェントの記憶の件数が上限以下かを確認する","処理":"件数と上限の型と範囲を確認し、件数が上限以下なら ok、超えていれば問題「記憶が多すぎる」を返す","引数":{"count":"記憶の件数（int、0 以上）","limit":"上限（int、1 以上）"},"戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":{"TypeError":"count または limit が int でない（bool を含む）時","ValueError":"count が負、または limit が 1 未満の時"}}
def neo_agent_memory_limit_check(count: int, limit: int) -> dict:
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
    return {"ok": False, "problems": ["記憶が多すぎる"]}
