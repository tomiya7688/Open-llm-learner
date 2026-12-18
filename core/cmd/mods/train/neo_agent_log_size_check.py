# 判断: 純粋関数。副作用なし。
# 記録の行数が上限以下かを判定する（U9199）。超えた時だけ「記録が多すぎる」を問題に入れる。
# {"責務":"記録の行数が上限以下かを判定する","処理":"行数が上限以下なら ok、超えたら「記録が多すぎる」を問題に入れて返す","引数":"lines: 記録の行数（int、0 以上）、limit: 上限（int、1 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: 型が違う、または bool の場合。ValueError: lines が負、または limit が 1 未満の場合"}


# {"責務":"記録の行数が上限以下かを判定する","処理":"型と範囲を検査し、行数が上限以下なら ok、超えたら問題を返す","引数":"lines: 記録の行数（int、0 以上）、limit: 上限（int、1 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: int でない、または bool の場合。ValueError: lines が負、または limit が 1 未満の場合"}
def neo_agent_log_size_check(lines: int, limit: int) -> dict:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(lines, bool) or not isinstance(lines, int):
        raise TypeError("lines は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if lines < 0:
        raise ValueError("lines は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えたら多すぎることを問題として返す
    if lines <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["記録が多すぎる"]}
