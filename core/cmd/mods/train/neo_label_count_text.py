# 判断: クラス別件数は 0 以上の int とする。負の件数は数えた結果として成り立たないため ValueError とする。同数の場合は最多と最少が同じ値になる。


# {"責務": "クラス別件数から最多と最少の件数を日本語の一行にする", "処理": "一覧の最大と最小を求め、「最多 N 件 / 最少 M 件」の形で返す", "引数": {"counts": "クラス別件数の一覧（list[int]）。空でなく、各要素は 0 以上"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "counts が list でない、または要素が int でない（bool を含む）", "ValueError": "counts が空、または要素が負"}}
def neo_label_count_text(counts: list) -> str:
    # 型を先に確認する（一覧と各要素は bool を整数として扱わない）
    if not isinstance(counts, list):
        raise TypeError("counts は list で指定してください")
    for value in counts:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("counts の要素は int で指定してください")
    # 値の範囲を確認する
    if len(counts) == 0:
        raise ValueError("counts は空でない必要があります")
    for value in counts:
        if value < 0:
            raise ValueError("counts の要素は 0 以上である必要があります")
    return f"最多 {max(counts)} 件 / 最少 {min(counts)} 件"
