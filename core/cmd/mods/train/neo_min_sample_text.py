# 判断: 件数は 1 以上の int のみ受け付ける。0 や負の件数は意味を持たないため ValueError とする。bool は整数として扱わず TypeError とする。


# {"責務": "最低件数の要求を日本語の一行にする", "処理": "件数をそのまま埋め込んで「最低 N 件」の形で返す", "引数": {"n": "最低件数（int）。1 以上"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "n が int でない（bool を含む）", "ValueError": "n が 1 未満"}}
def neo_min_sample_text(n: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int で指定してください")
    # 値の範囲を確認する
    if n < 1:
        raise ValueError("n は 1 以上である必要があります")
    return f"最低 {n} 件"
