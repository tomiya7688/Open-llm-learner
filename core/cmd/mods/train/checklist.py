"""持ち物の確認表で、まだチェックされていない項目を返す純粋な関数（U4203）。

外部への通信・ファイルの読み書きはしない。
"""

# {
#   "責務": { "unchecked_items": "項目の一覧から、チェック済みでない項目を元の順で返す" },
#   "処理": [
#     "itemsとcheckedが文字列の一覧か検査する",
#     "itemsに重複が無いか検査する",
#     "checkedの各項目がitemsにあるか検査する",
#     "itemsの順に、checkedに無いものを集める"
#   ],
#   "引数": {
#     "items": "確認表の項目名（文字列）の一覧。重複不可",
#     "checked": "チェック済みの項目名（文字列）の一覧。itemsに含まれること"
#   },
#   "戻り値": { "remaining": "未チェックの項目名のlist。items の順序を保つ" },
#   "エラー": {
#     "ValueError": "一覧でない、要素が文字列でない、項目が重複する、またはcheckedの項目がitemsに無い"
#   },
#   "補足": [
#     "一致は完全一致で比べる。空白の除去や大文字小文字の読み替えはしない"
#   ]
# }
def unchecked_items(items, checked):
    # 両方の引数を検査する
    item_list = _as_str_list(items, "items")
    checked_list = _as_str_list(checked, "checked")
    # 項目名に重複があれば、どの行をチェックしたか決められないので拒否する
    if len(set(item_list)) != len(item_list):
        raise ValueError("items に重複する項目があります")
    # チェック済みの名前は必ず確認表にある項目でなければならない
    known = set(item_list)
    for name in checked_list:
        if name not in known:
            raise ValueError(f"checked の項目が items にありません: {name!r}")
    # チェック済みに無い項目を元の順で残す
    checked_set = set(checked_list)
    remaining = [name for name in item_list if name not in checked_set]
    return remaining


# {
#   "責務": { "_as_str_list": "引数が文字列の一覧であることを確かめて、そのlistを返す" },
#   "処理": ["list または tuple か確かめる", "各要素が文字列か確かめる"],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラー文に出す引数名"
#   },
#   "戻り値": { "items": "検査済みの要素を持つlist" },
#   "エラー": { "ValueError": "listでもtupleでもない、または要素が文字列でない" },
#   "補足": []
# }
def _as_str_list(value, name):
    # 一覧の型を確かめる
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} は一覧で指定してください")
    # 要素が文字列か確かめる
    for entry in value:
        if not isinstance(entry, str):
            raise ValueError(f"{name} の要素は文字列で指定してください")
    return list(value)
