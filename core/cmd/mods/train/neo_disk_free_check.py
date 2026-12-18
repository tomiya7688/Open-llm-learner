# 判断: 純粋関数。副作用なし。


# {"責務": "空き容量が必要量以上かを判定する", "処理": "free_bytes が required_bytes 以上なら ok、足りなければ問題を 1 件入れて返す", "引数": {"free_bytes": "空き容量（バイト）。0 以上の int", "required_bytes": "必要量（バイト）。0 以上の int"}, "戻り値": "{ok: bool, problems: 文字列のリスト} の辞書", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "引数が負"}}
def disk_free_check(free_bytes: int, required_bytes: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(free_bytes, bool) or not isinstance(free_bytes, int):
        raise TypeError("free_bytes は int で指定してください")
    if isinstance(required_bytes, bool) or not isinstance(required_bytes, int):
        raise TypeError("required_bytes は int で指定してください")
    # 値の範囲を確認する（0 以上）
    if free_bytes < 0:
        raise ValueError("free_bytes は 0 以上である必要があります")
    if required_bytes < 0:
        raise ValueError("required_bytes は 0 以上である必要があります")
    # 空き容量が必要量に届くかを判定する
    if free_bytes >= required_bytes:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["空き容量が不足"]}
