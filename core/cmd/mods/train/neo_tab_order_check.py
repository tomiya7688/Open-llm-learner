# 判断: タブ順が空の場合は ValueError にする（順番を決められないため）。重複と要素の型違いは判定の対象とし、重複は problems に載せる。リストでない入力は TypeError とする。


# {"責務": "タブの順番に重複がないか確認する", "処理": "order が空なら ValueError にする。要素が重複していなければ ok、重複していれば problems に「タブ順の重複」を入れる", "引数": {"order": "タブ名の list[str]。空でないこと"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "order が list でない、または要素が str でない", "ValueError": "order が空"}}
def neo_tab_order_check(order: list[str]) -> dict:
    # 型を先に確認する
    if not isinstance(order, list):
        raise TypeError("order は list[str] で指定してください")
    for item in order:
        if not isinstance(item, str):
            raise TypeError("order の要素は str で指定してください")
    # 空のタブ順は判定できないので拒否する
    if len(order) == 0:
        raise ValueError("order は空でない list で指定してください")
    # 重複があれば問題として返す
    if len(set(order)) != len(order):
        return {"ok": False, "problems": ["タブ順の重複"]}
    return {"ok": True, "problems": []}
