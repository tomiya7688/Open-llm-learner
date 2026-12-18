# 判断: チャンク数は「(長さ - 重なり) を歩幅（チャンク長 - 重なり）で割って切り上げ」、最低 1 とする。長さ 0 は 0 件。重なりはチャンク長未満を必須とし、違反は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "文章の長さからチャンク数を求め、「N 片」の表示文字列を作る", "処理": "length が 0 なら 0、それ以外は ceil((length - overlap) / (chunk_len - overlap)) を求め、1 未満なら 1 にして「N 片」で返す", "引数": {"length": "文章の長さ。0 以上の int", "chunk_len": "チャンク長。1 以上の int", "overlap": "重なり。0 以上でチャンク長未満の int"}, "戻り値": "表示用の文字列（例: 4 片）", "エラー": {"TypeError": "いずれかの引数が int でない（bool を含む）", "ValueError": "length が負、chunk_len が 1 未満、overlap が負、または overlap が chunk_len 以上"}}
def neo_chunk_count_text(length: int, chunk_len: int, overlap: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    if isinstance(chunk_len, bool) or not isinstance(chunk_len, int):
        raise TypeError("chunk_len は int で指定してください")
    if isinstance(overlap, bool) or not isinstance(overlap, int):
        raise TypeError("overlap は int で指定してください")
    # 値の範囲を確認する
    if length < 0:
        raise ValueError("length は 0 以上である必要があります")
    if chunk_len < 1:
        raise ValueError("chunk_len は 1 以上である必要があります")
    if overlap < 0:
        raise ValueError("overlap は 0 以上である必要があります")
    if overlap >= chunk_len:
        raise ValueError("overlap は chunk_len 未満である必要があります")
    # 長さ 0 のときは 0 片とする
    if length == 0:
        return "0 片"
    # 歩幅で割って切り上げ（整数の切り上げ）し、最低 1 片とする
    step = chunk_len - overlap
    count = -(-(length - overlap) // step)
    count = max(1, count)
    return f"{count} 片"
