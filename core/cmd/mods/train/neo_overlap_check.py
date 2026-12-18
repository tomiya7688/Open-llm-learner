# 判断: 重なりがチャンク長未満なら ok、以上なら problems に理由を入れる。チャンク長が 1 未満または重なりが負の場合は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "チャンク長と重なりの組み合わせが妥当かを判定する", "処理": "overlap が chunk_len 未満なら ok、以上なら problems に「重なりが大きすぎる」を入れて返す", "引数": {"chunk_len": "チャンク長。1 以上の int", "overlap": "重なり。0 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "chunk_len または overlap が int でない（bool を含む）", "ValueError": "chunk_len が 1 未満、または overlap が負"}}
def neo_overlap_check(chunk_len: int, overlap: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(chunk_len, bool) or not isinstance(chunk_len, int):
        raise TypeError("chunk_len は int で指定してください")
    if isinstance(overlap, bool) or not isinstance(overlap, int):
        raise TypeError("overlap は int で指定してください")
    # 値の範囲を確認する
    if chunk_len < 1:
        raise ValueError("chunk_len は 1 以上である必要があります")
    if overlap < 0:
        raise ValueError("overlap は 0 以上である必要があります")
    # 重なりがチャンク長未満なら妥当とする
    if overlap < chunk_len:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["重なりが大きすぎる"]}
