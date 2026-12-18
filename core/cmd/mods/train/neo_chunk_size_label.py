# 判断: 1 件の文字数は 1 以上の整数のみ受け付ける。0 以下は範囲外の ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "1 件あたりの文字数の表示文字列を作る", "処理": "size が 1 以上の int か確認し、「1 件あたり N 文字」の形で返す", "引数": {"size": "1 件の文字数。1 以上の int"}, "戻り値": "表示用の文字列（例: 1 件あたり 500 文字）", "エラー": {"TypeError": "size が int でない（bool を含む）", "ValueError": "size が 1 未満"}}
def neo_chunk_size_label(size: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError("size は int で指定してください")
    # 値の範囲を確認する
    if size < 1:
        raise ValueError("size は 1 以上である必要があります")
    return f"1 件あたり {size} 文字"
