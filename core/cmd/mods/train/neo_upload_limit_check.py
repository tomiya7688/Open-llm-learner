# 判断: 1MB は 1024 × 1024 バイトとする。size_bytes は 0 以上、limit_mb は 1 以上の int とし、範囲外は ValueError、bool を含む型違いは TypeError とする。上限超過は例外にせず problems で返す。


# {"責務": "アップロードされたファイルのサイズが上限以内かを判定する", "処理": "size_bytes を上限のバイト数（limit_mb × 1024 × 1024）と比べ、超えていれば problems に説明を入れる", "引数": {"size_bytes": "ファイルのバイト数。0 以上の int", "limit_mb": "上限（MB）。1 以上の int"}, "戻り値": "{\"ok\": 上限以下なら True, \"problems\": 問題の説明のリスト}", "エラー": {"TypeError": "size_bytes または limit_mb が int でない（bool を含む）", "ValueError": "size_bytes が負、または limit_mb が 1 未満"}}
def neo_upload_limit_check(size_bytes: int, limit_mb: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    if isinstance(limit_mb, bool) or not isinstance(limit_mb, int):
        raise TypeError("limit_mb は int で指定してください")
    # 値の範囲を確認する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    if limit_mb < 1:
        raise ValueError("limit_mb は 1 以上である必要があります")
    # 上限をバイト数にして比べる
    limit_bytes = limit_mb * 1024 * 1024
    if size_bytes <= limit_bytes:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["サイズ上限を超えた"]}
