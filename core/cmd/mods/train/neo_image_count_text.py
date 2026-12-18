# 判断: 枚数は 0 以上の整数だけを受け付け、負の枚数や小数は表示せず拒否する。
# {"責務": "添付画像の枚数を日本語の一行にする", "処理": "枚数を「画像 N 枚」の形に整形する", "引数": {"count": "添付枚数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def image_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の枚数は拒否する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"画像 {count} 枚"
