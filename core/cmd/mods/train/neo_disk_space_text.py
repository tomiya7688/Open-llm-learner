# 判断: 単位は 1024 進で選び、B 以外は小数第1位で表示する。B 未満は整数のまま表示する。負は ValueError、型違い（bool を含む）は TypeError とする。
UNITS = ("B", "KB", "MB", "GB", "TB", "PB")


# {"責務": "空き容量を単位付きの表示文字列にする", "処理": "バイト数を 1024 で割れる限り単位を上げ（表示上 1024.0 になる時も上げる）、「12.5 GB」の形にする", "引数": {"num_bytes": "空き容量（バイト）。0 以上の int"}, "戻り値": "例 12.5 GB の表示用文字列", "エラー": {"TypeError": "num_bytes が int でない（bool を含む）", "ValueError": "num_bytes が負"}}
def disk_space_text(num_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(num_bytes, bool) or not isinstance(num_bytes, int):
        raise TypeError("num_bytes は int で指定してください")
    if num_bytes < 0:
        raise ValueError("num_bytes は 0 以上である必要があります")
    # 1024 バイト未満は整数のまま表示する
    if num_bytes < 1024:
        return f"{num_bytes} B"
    value = float(num_bytes)
    index = 0
    # 表示上 1024.0 以上になる間は単位を上げる（最大単位で止める）
    while index < len(UNITS) - 1 and round(value, 1) >= 1024:
        value /= 1024
        index += 1
    return f"{value:.1f} {UNITS[index]}"
