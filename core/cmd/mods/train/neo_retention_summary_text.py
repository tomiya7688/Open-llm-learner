# 判断: 単位は 1024 進で B・KB・MB・GB・TB を使う。B 以外は小数第 2 位までとし、末尾の 0 と小数点は残さない。
# {"責務": "保持しているチェックポイントの件数と合計サイズを日本語の一行にする", "処理": "合計バイトを 1024 で繰り返し割って適切な単位を選び、「N 件・サイズ」の形の文字列にする", "引数": {"count": "保持件数（int, 0 以上）", "total_bytes": "合計バイト（int, 0 以上）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "count か total_bytes が int でない（bool を含む）", "ValueError": "count か total_bytes が負"}}
def retention_summary_text(count: int, total_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("count", count), ("total_bytes", total_bytes)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 負の値は扱わない
    for name, value in (("count", count), ("total_bytes", total_bytes)):
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    units = ("B", "KB", "MB", "GB", "TB")
    size = float(total_bytes)
    unit_index = 0
    # 1024 で割り、最大の単位（TB）まで進める
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    if unit_index == 0:
        size_text = f"{total_bytes} B"
    else:
        # 小数第 2 位までにし、末尾の 0 と小数点を取り除く
        size_text = f"{size:.2f}".rstrip("0").rstrip(".") + f" {units[unit_index]}"
    return f"{count} 件・{size_text}"
