# 判断: 純粋関数。副作用なし。


# {"責務": "BPE の統合回数が語彙の上限以下かを確認する", "処理": "統合の回数が語彙の上限以下なら ok、超えたら problems に「統合の回数が多すぎる」を入れて返す", "引数": {"merge_count": "統合の回数（int）。0 以上", "vocab_limit": "語彙の上限（int）。1 以上"}, "戻り値": "{\"ok\": bool, \"problems\": [str] の辞書}", "エラー": {"TypeError": "merge_count または vocab_limit が int でない（bool を含む）", "ValueError": "merge_count が負、または vocab_limit が 1 未満"}}
def neo_bpe_merge_count_check(merge_count: int, vocab_limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(merge_count, bool) or not isinstance(merge_count, int):
        raise TypeError("merge_count は int で指定してください")
    if isinstance(vocab_limit, bool) or not isinstance(vocab_limit, int):
        raise TypeError("vocab_limit は int で指定してください")
    # 値の範囲を確認する
    if merge_count < 0:
        raise ValueError("merge_count は 0 以上である必要があります")
    if vocab_limit < 1:
        raise ValueError("vocab_limit は 1 以上である必要があります")
    # 上限以下なら問題なし、超えたら理由を一つ入れる
    if merge_count <= vocab_limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["統合の回数が多すぎる"]}
