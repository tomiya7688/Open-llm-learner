# 判断: 純粋関数。副作用なし。
# {"責務":"検索の範囲が使える値かを確かめる","処理":"scope の型を確かめ、all・this_chat・this_folder のいずれかでなければ problems に入れる","引数":{"scope":"検索の範囲（str）"},"戻り値":"ok（bool）と problems（問題の文字列の list）を持つ dict","エラー":{"TypeError":"scope が str でない"}}
def neo_chat_search_scope_check(scope: str) -> dict:
    # str 以外は範囲として扱わず型エラーにする
    if not isinstance(scope, str):
        raise TypeError("scope は str で指定してください")
    problems = []
    # 使える範囲の値に無ければ問題にする
    if scope not in ("all", "this_chat", "this_folder"):
        problems.append("検索の範囲は all・this_chat・this_folder のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
