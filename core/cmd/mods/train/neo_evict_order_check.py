# 判断: 純粋関数。副作用なし。


# {"責務": "退避の順番が使える形かを確かめる", "処理": "順番が空でないことと、同じ名前が重なっていないことを確かめ、違いを problems に入れる", "引数": {"order": "退避の順番。str の list"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。問題が無ければ ok は True", "エラー": {"TypeError": "order が list でない、または要素が str でない"}}
def neo_evict_order_check(order: list[str]) -> dict:
    # 型を先に確認する（list と、その要素の str を確かめる）
    if not isinstance(order, list):
        raise TypeError("order は list で指定してください")
    for item in order:
        if not isinstance(item, str):
            raise TypeError("order の要素は str で指定してください")
    problems = []
    # 空の順番は退避できないので問題にする
    if len(order) == 0:
        problems.append("退避の順番が空")
    # 2 回目以降に出てきた名前を重複として集める（同じ名前は 1 回だけ記録する）
    seen = set()
    duplicates = []
    for item in order:
        if item in seen and item not in duplicates:
            duplicates.append(item)
        seen.add(item)
    if duplicates:
        problems.append("退避の順番に重複がある: " + "、".join(duplicates))
    return {"ok": not problems, "problems": problems}
