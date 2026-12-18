# 判断: 操作領域の一辺は 24 以上の int を ok とし、未満は ValueError にせず problems で返す。bool は整数として扱わず TypeError とする。


# {"責務": "操作領域の一辺が押しやすい大きさかを検査する", "処理": "size_px が 24 以上なら ok、未満なら problems に「押しにくい（24px 未満）」を入れて返す", "引数": {"size_px": "操作領域の一辺（px）。int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "size_px が int でない（bool を含む）"}}
def neo_click_target_check(size_px: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size_px, bool) or not isinstance(size_px, int):
        raise TypeError("size_px は int で指定してください")
    # 24px 以上を許容する
    if size_px >= 24:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["押しにくい（24px 未満）"]}
