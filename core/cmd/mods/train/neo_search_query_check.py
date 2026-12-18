# 判断: 純粋関数。副作用なし。
# {"責務":"検索語が検索可能な長さかを検査する","処理":"型を検査し、空（空白のみを含む）または 200 字超なら problems に「検索語が不正」を入れ、それ以外は ok を返す","引数":{"query":"検索語（str）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":{"TypeError":"query が str 以外"}}
def neo_search_query_check(query: str) -> dict:
    # 型が違う時は内容を解釈せず TypeError にする
    if not isinstance(query, str):
        raise TypeError("検索語は文字列で指定してください")
    # 空白だけの検索語も空と同じ扱いにし、意味のない検索を防ぐ
    is_empty = query.strip() == ""
    # 200 字を超える検索語は受け付けない上限を設ける
    is_too_long = len(query) > 200
    if is_empty or is_too_long:
        return {"ok": False, "problems": ["検索語が不正"]}
    return {"ok": True, "problems": []}
