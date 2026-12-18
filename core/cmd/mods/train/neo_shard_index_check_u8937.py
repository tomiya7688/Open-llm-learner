# 判断: 純粋関数。副作用なし。
# {"責務": "分割番号が分割数の範囲内かを検査する", "処理": "分割番号が分割数未満なら ok、以上なら問題として「分割番号が範囲外」を入れる", "引数": {"index": "分割番号。0 以上の int（bool は不可）", "count": "分割数。1 以上の int（bool は不可）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "index または count が int でない、または bool", "ValueError": "index が 0 未満、または count が 1 未満"}}
def shard_index_check(index: int, count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index は int で指定してください")
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if index < 0:
        raise ValueError("index は 0 以上である必要があります")
    if count < 1:
        raise ValueError("count は 1 以上である必要があります")
    # 分割番号が分割数未満なら範囲内とする
    if index < count:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["分割番号が範囲外"]}
