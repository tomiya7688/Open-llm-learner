# 判断: 合計が上限以下なら ok、超えたら problems に「保存の上限超過」を入れて返す。合計が負、上限が 1 未満、型違い（bool を含む）は例外にする。


# {"責務": "保存の合計が上限以内かを判定する", "処理": "total_bytes が cap_bytes 以下なら ok を真にして problems を空にし、超えたら ok を偽にして「保存の上限超過」を problems に入れる", "引数": {"total_bytes": "保存の合計（バイト）。0 以上の int", "cap_bytes": "保存の上限（バイト）。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "total_bytes が負、または cap_bytes が 1 未満"}}
def neo_storage_cap_check(total_bytes: int, cap_bytes: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(total_bytes, bool) or not isinstance(total_bytes, int):
        raise TypeError("total_bytes は int で指定してください")
    if isinstance(cap_bytes, bool) or not isinstance(cap_bytes, int):
        raise TypeError("cap_bytes は int で指定してください")
    # 値の範囲を確認する
    if total_bytes < 0:
        raise ValueError("total_bytes は 0 以上である必要があります")
    if cap_bytes < 1:
        raise ValueError("cap_bytes は 1 以上である必要があります")
    # 上限以下なら問題なし、超えたら問題を 1 件入れる
    if total_bytes <= cap_bytes:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["保存の上限超過"]}
