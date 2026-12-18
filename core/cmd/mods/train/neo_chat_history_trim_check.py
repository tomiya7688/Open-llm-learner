# 判断: 純粋関数。副作用なし。
# {"責務": "会話履歴の数が上限以下かを判定し、超えていれば切り詰めの問題を返す", "処理": "history_count と limit の型と範囲を確認し、history_count が limit 以下なら ok、超えていれば problems に「履歴を切り詰める必要あり」を入れる", "引数": {"history_count": "履歴の数。0 以上の int", "limit": "上限。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": [...]} の dict", "エラー": {"TypeError": "history_count または limit が int でない（bool を含む）", "ValueError": "history_count が負、または limit が 1 未満"}}
def chat_history_trim_check(history_count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(history_count, bool) or not isinstance(history_count, int):
        raise TypeError("history_count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if history_count < 0:
        raise ValueError("history_count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えていれば問題を記録する
    if history_count <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["履歴を切り詰める必要あり"]}
