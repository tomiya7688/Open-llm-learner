# 判断: 連番は「先頭から順に 0, 1, 2, …」の並びを求める（並べ替えて集合が合うだけでは不可）。空の列、重複、欠番は問題として {ok:false} で返す。型違い（bool を含む）は TypeError とする。
# {"責務": "分割番号の列が 0 から順に連番かを確かめる", "処理": "列の型と各要素の型を確かめ、先頭から i 番目が i になっているかを見る", "引数": {"indices": "分割番号の int の list。1 件以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "indices が list でない、または要素が int でない（bool を含む）", "ValueError": "indices が空"}}
def neo_shard_order_check(indices: list) -> dict:
    # 列そのものの型を確認する
    if not isinstance(indices, list):
        raise TypeError("indices は list で指定してください")
    # 要素の型を確認する（bool は int として扱わない）
    for value in indices:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("indices の要素は int で指定してください")
    if not indices:
        raise ValueError("indices は 1 件以上である必要があります")
    # 先頭から順に 0, 1, 2, … となっているかを確かめる
    if all(value == position for position, value in enumerate(indices)):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["分割番号が連番でない"]}
