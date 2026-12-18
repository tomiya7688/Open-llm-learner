# 判断: 純粋関数。副作用なし。

# 必ず含むべき分け方の名前
_REQUIRED_SPLITS = ("train", "valid", "test")

# {"責務": "データの分け方の名前に必要な 3 つが揃っているかを確かめる", "処理": "train・valid・test を全部含めば ok、足りないものを名前順に problems に入れる", "引数": {"names": "データの分け方の名前（list[str]）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "names が list でない、または要素が str でない"}}
def neo_dataset_split_names_check(names: list) -> dict:
    # 型を先に確認する（list と、その中の全要素の str を確かめる）
    if not isinstance(names, list):
        raise TypeError("names は list で指定してください")
    for item in names:
        if not isinstance(item, str):
            raise TypeError("names の要素は str で指定してください")
    # 必要な名前のうち、含まれていないものを名前順に集める
    present = set(names)
    missing = sorted(name for name in _REQUIRED_SPLITS if name not in present)
    return {"ok": not missing, "problems": missing}
