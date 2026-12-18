# 判断: 純粋関数。副作用なし。
# {"責務":"検索語が使えるかを確かめる","処理":"検索語が空白だけでないこと、200 文字以下であることを確かめ、問題を一覧にする","引数":{"query":"検索語（str）"},"戻り値":"ok（bool）と problems（問題の文字列の list）を持つ dict","エラー":{"TypeError":"query が str でない"}}
def neo_chat_search_query_check(query: str) -> dict:
    # str 以外は検索語として扱わず型エラーにする
    if not isinstance(query, str):
        raise TypeError("query は str で指定してください")
    problems = []
    # 空白だけの検索語は使えない
    if query.strip() == "":
        problems.append("検索語が空です")
    # 200 文字を超える検索語は使えない
    if len(query) > 200:
        problems.append("検索語は 200 文字以下にしてください")
    return {"ok": not problems, "problems": problems}
