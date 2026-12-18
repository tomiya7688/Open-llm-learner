# 判断: 純粋関数。副作用なし。
# 停止文字列は空でない list[str] とし、各要素は空文字でない str とする。要素の型違いは TypeError とする。


# {"責務": "停止文字列の集まりが使える形かを確かめる", "処理": "リストが空でなく、各要素が空文字でなければ ok。違えば problems に理由を入れて返す", "引数": {"stop_seqs": "停止文字列の集まり（list[str]）"}, "戻り値": "ok（bool）と problems（list[str]）を持つ辞書", "エラー": {"TypeError": "stop_seqs が list でない、または要素が str でない（bool を含む）"}}
def neo_stop_seq_check(stop_seqs: list) -> dict:
    # 型を先に確認する（list であること、各要素が str であること）
    if not isinstance(stop_seqs, list):
        raise TypeError("stop_seqs は list で指定してください")
    for item in stop_seqs:
        if isinstance(item, bool) or not isinstance(item, str):
            raise TypeError("stop_seqs の要素は str で指定してください")
    # 内容を確かめ、問題を順番どおりに集める
    problems = []
    if len(stop_seqs) == 0:
        problems.append("停止文字列が無い")
    if any(item == "" for item in stop_seqs):
        problems.append("空の停止文字列がある")
    return {"ok": len(problems) == 0, "problems": problems}
