# 判断: 純粋関数。副作用なし。
# {"責務":"検索語から「検索: 語」の表示文を作る","処理":"query の型を確かめ、前後の空白を取る。空白だけなら ValueError にし、残りを「検索: 」の後ろに付ける","引数":{"query":"検索語（str）"},"戻り値":"「検索: 語」の str","エラー":{"TypeError":"query が str でない","ValueError":"前後の空白を取った後が空"}}
def neo_chat_search_query_text(query: str) -> str:
    # 型を先に確かめる
    if not isinstance(query, str):
        raise TypeError("query は str で指定してください")
    # 前後の空白を取り、空白だけなら値エラーにする
    trimmed = query.strip()
    if trimmed == "":
        raise ValueError("検索語が空です")
    return f"検索: {trimmed}"
