# 判断: 純粋関数。副作用なし。
# {"責務":"会話の件数が上限以下かを判定し、超えていれば問題を返す","処理":"count と limit の型と範囲を確認し、count が limit 以下なら ok、超えていれば problems に「会話が多すぎる」を入れる","引数":{"count":"会話の件数。0 以上の int","limit":"上限。1 以上の int"},"戻り値":"{\"ok\": bool, \"problems\": [...]} の dict","エラー":{"TypeError":"count または limit が int でない（bool を含む）","ValueError":"count が負、または limit が 1 未満"}}
def chat_session_limit_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えていれば問題を記録する
    if count <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["会話が多すぎる"]}
