# 判断: 1GB は 1024×1024×1024 バイトとし、表示は小数 1 桁の書式（Python の既定の丸め）に従う。bool は整数として扱わず TypeError にする。負の値は ValueError にする。
# 1GB のバイト数（1024×1024×1024）
GIB_BYTES = 1024 * 1024 * 1024


# {"責務": "バイト数を GB 単位の表示文字列にする", "処理": "バイト数を 1024×1024×1024 で割り、小数 1 桁にして「N.N GB」の形にする", "引数": {"size_bytes": "バイト数（int。0 以上）"}, "戻り値": "「N.N GB」の形の文字列", "エラー": {"TypeError": "size_bytes が int でない（bool を含む）", "ValueError": "size_bytes が負"}}
def export_gb_text(size_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    # 負の値は拒否する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    # GB に換算し、小数 1 桁で表示する
    gb = size_bytes / GIB_BYTES
    return f"{gb:.1f} GB"
