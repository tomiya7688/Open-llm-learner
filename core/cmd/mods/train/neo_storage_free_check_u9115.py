# 判断: 純粋関数。副作用なし。


# {"責務":"空き容量が必要量以上あるかを検査する","処理":"両引数の型と範囲を確認し、空き容量が必要量以上なら ok、足りなければ problems に理由を入れる","引数":"free_bytes: 空き容量（int 0 以上、バイト）。need_bytes: 必要量（int 0 以上、バイト）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"bool・非 int は TypeError。負の値は ValueError"}
def neo_storage_free_check_u9115(free_bytes: int, need_bytes: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    for name, value in (("free_bytes", free_bytes), ("need_bytes", need_bytes)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 負のバイト数は仕様外
    if free_bytes < 0:
        raise ValueError("free_bytes は 0 以上で指定してください")
    if need_bytes < 0:
        raise ValueError("need_bytes は 0 以上で指定してください")
    # 必要量と同じ量なら足りているとみなす
    if free_bytes >= need_bytes:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["容量が足りない"]}
