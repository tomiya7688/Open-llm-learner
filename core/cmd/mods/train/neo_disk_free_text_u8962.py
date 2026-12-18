# 判断: 純粋関数。副作用なし。


# {"責務": "空き容量を GB 表示の文字列にする", "処理": "バイトを 1024 進の GB に換算し、小数 1 桁に切り捨てて「N.N GB」の形で返す。整数演算で誤差を避ける", "引数": {"free_bytes": "空き容量（バイト）。0 以上の int"}, "戻り値": "「N.N GB」の形の文字列", "エラー": {"TypeError": "free_bytes が int でない（bool を含む）", "ValueError": "free_bytes が負"}}
def disk_free_text_u8962(free_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(free_bytes, bool) or not isinstance(free_bytes, int):
        raise TypeError("free_bytes は int で指定してください")
    # 値の範囲を確認する（0 以上）
    if free_bytes < 0:
        raise ValueError("free_bytes は 0 以上である必要があります")
    # 0.1 GB 単位に切り捨てる（1 GB = 1024 の 3 乗バイト）
    tenths = free_bytes * 10 // (1024 ** 3)
    return f"{tenths // 10}.{tenths % 10} GB"
