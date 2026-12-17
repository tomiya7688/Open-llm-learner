# 判断: 単位は 1024 進の B/KB/MB/GB/TB とし、小数第2位まで表示する。合計は整数のまま加算して誤差を出さない。
_UNITS = ["B", "KB", "MB", "GB", "TB"]


# {"責務": "分割ファイルのバイト数の合計を単位付きの文字列にする", "処理": "各要素を検査して合計し、1024 進で単位を選んで小数第2位の文字列にする", "引数": {"sizes": "分割ファイルのバイト数のリスト。要素は 0 以上の int で 1 件以上"}, "戻り値": "例 1.25 GB の形の文字列", "エラー": {"TypeError": "sizes が list でない、または要素が int でない（bool を含む）", "ValueError": "sizes が空、または要素が負"}}
def shard_total_text(sizes: list) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(sizes, list):
        raise TypeError("sizes は list で指定してください")
    if len(sizes) == 0:
        raise ValueError("sizes は 1 件以上必要です")
    for size in sizes:
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError("sizes の要素は int で指定してください")
        if size < 0:
            raise ValueError("sizes の要素は 0 以上である必要があります")
    total = sum(sizes)
    # 1024 未満はバイトのまま表示する
    if total < 1024:
        return f"{total} B"
    # 小数第2位で丸めた値が 1024 以上になったら次の単位へ上げる
    index = 1
    value = total / 1024
    while round(value, 2) >= 1024 and index < len(_UNITS) - 1:
        index += 1
        value = total / (1024 ** index)
    return f"{value:.2f} {_UNITS[index]}"
