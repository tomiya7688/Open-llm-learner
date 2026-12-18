# 判断: 比の判定は整数の掛け算で行い、浮動小数の誤差を避ける。最大が最小の 3 倍以下なら ok、超えたら偏りとする。空の一覧、0 以下の件数は ValueError、型違いは TypeError とする。


# {"責務": "クラス別件数の偏りを判定し、問題の一覧を返す", "処理": "最大と最小の比が 3 以下なら ok、超えたら problems に「偏りが大きい」を入れる。比較は max > 3 * min で行う", "引数": {"counts": "クラス別件数の一覧（list[int]）。空でなく、各要素は 1 以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "counts が list でない、または要素が int でない（bool を含む）", "ValueError": "counts が空、または要素が 1 未満"}}
def neo_split_balance_check(counts: list) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(counts, list):
        raise TypeError("counts は list で指定してください")
    for value in counts:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("counts の要素は int で指定してください")
    # 値の範囲を確認する
    if len(counts) == 0:
        raise ValueError("counts は空でない必要があります")
    for value in counts:
        if value < 1:
            raise ValueError("counts の要素は 1 以上である必要があります")
    # 最大が最小の 3 倍を超えたら偏りとする（整数の比較で判定する）
    problems = []
    if max(counts) > 3 * min(counts):
        problems.append("偏りが大きい")
    return {"ok": len(problems) == 0, "problems": problems}
