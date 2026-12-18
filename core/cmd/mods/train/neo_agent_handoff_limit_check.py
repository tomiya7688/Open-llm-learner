# 判断: 純粋関数。副作用なし。


# {"責務":"引き継ぎの文字数が上限以下かを確認する","処理":"型と範囲を確認し、文字数が上限以下なら ok、超えたら問題を返す","引数":{"length":"引き継ぎの文字数（int、0 以上）","limit":"上限の文字数（int、1 以上）"},"戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":{"TypeError":"length または limit が int でない時（bool を含む）","ValueError":"length が負、または limit が 1 未満の時"}}
def neo_agent_handoff_limit_check(length: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if length < 0:
        raise ValueError("length は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    if length <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["引き継ぎの文字数が上限を超えている"]}
