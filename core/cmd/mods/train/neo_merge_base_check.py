# 判断: ハッシュの比較は文字列の完全一致とする。表記の正規化は行わない。型違いは TypeError とする。


# {"責務": "アダプタの元の基底と現在の基底が同じかを確認する", "処理": "両方のハッシュを比較し、一致なら ok、不一致なら problems に「基底が違う」を入れる", "引数": {"adapter_base_hash": "アダプタが作られた元の基底のハッシュ。str", "current_base_hash": "現在の基底のハッシュ。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "いずれかが str でない"}}
def neo_merge_base_check(adapter_base_hash: str, current_base_hash: str) -> dict:
    # 型を先に確認する
    if not isinstance(adapter_base_hash, str):
        raise TypeError("adapter_base_hash は str で指定してください")
    if not isinstance(current_base_hash, str):
        raise TypeError("current_base_hash は str で指定してください")
    # 一致すれば問題なし、不一致なら問題を一件入れる
    if adapter_base_hash == current_base_hash:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["基底が違う"]}
