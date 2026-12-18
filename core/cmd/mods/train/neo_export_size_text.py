# 判断: 純粋関数。副作用なし。
# 空きがサイズの 1.5 倍以上かは、浮動小数を使わず整数の掛け算で比べる（free * 2 >= size * 3）。


# {"責務": "書き出しサイズと保存先の空きから、書き出せるかを日本語で返す", "処理": "空きがサイズの 1.5 倍以上なら「書き出せる」、未満なら「容量不足」を返す", "引数": {"size_bytes": "書き出しサイズ（バイト）。0 以上の int", "free_bytes": "保存先の空き（バイト）。0 以上の int"}, "戻り値": "「書き出せる」または「容量不足」", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "どちらかが負"}}
def neo_export_size_text(size_bytes: int, free_bytes: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    if isinstance(free_bytes, bool) or not isinstance(free_bytes, int):
        raise TypeError("free_bytes は int で指定してください")
    # 値の範囲を確認する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    if free_bytes < 0:
        raise ValueError("free_bytes は 0 以上である必要があります")
    # 空き >= サイズ × 1.5 を整数の掛け算で比べる（2 倍して 3 倍のサイズと比較）
    if free_bytes * 2 >= size_bytes * 3:
        return "書き出せる"
    return "容量不足"
