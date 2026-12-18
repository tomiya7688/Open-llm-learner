# 判断: 上限は MB を 1024×1024 倍してバイト数にし、上限ちょうどは ok とする。型違い（bool を含む）は TypeError、範囲外は ValueError とする。


# {"責務": "画像のバイト数が上限 MB 以下かを確認する", "処理": "size_bytes が limit_mb×1024×1024 以下なら ok、超えたら problems に「画像が大きすぎる」を入れる", "引数": {"size_bytes": "画像のバイト数。0 以上の int", "limit_mb": "上限（MB）。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "size_bytes が負、または limit_mb が 1 未満"}}
def neo_image_size_check_u8741(size_bytes: int, limit_mb: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    if isinstance(limit_mb, bool) or not isinstance(limit_mb, int):
        raise TypeError("limit_mb は int で指定してください")
    # 値の範囲を確認する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    if limit_mb < 1:
        raise ValueError("limit_mb は 1 以上である必要があります")
    # MB をバイトに換算して上限と比べる
    limit_bytes = limit_mb * 1024 * 1024
    if size_bytes <= limit_bytes:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["画像が大きすぎる"]}
