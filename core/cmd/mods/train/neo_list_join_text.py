# 判断: 入力は list のみ受け付け（tuple 等は TypeError）、要素は全て str でなければならない。0 件は空文字、1 件はそのまま、2 件は「A と B」、3 件以上は「A、B と C」の形にする。空文字の要素は検査せずそのまま連結する。
# 要素の str 以外が混じった時は、位置を示した TypeError にする。

# 内部: 区切りに使う語（前の要素の区切りは読点、最後の要素の前だけ「と」）
_SEPARATOR = "、"
_LAST_SEPARATOR = " と "


# 内部: 入力が list で、全ての要素が str かを確認する（bool や None も拒否）
def _check_items(items) -> None:
    # list 以外（tuple や str を含む）は受け付けない
    if not isinstance(items, list):
        raise TypeError("items は list で指定してください")
    # 要素ごとに型を確認し、どの位置が違うかを分かるように報告する
    for index, item in enumerate(items):
        if not isinstance(item, str):
            raise TypeError(f"items[{index}] は str で指定してください")


# 内部: 2 件以上の時に、最後の要素以外を読点でつなぐ
def _join_head(items: list) -> str:
    # 最後の 1 件を除いた部分を読点で連結する
    return _SEPARATOR.join(items[:-1])


# {"責務": "文字列のリストを「A、B と C」の形の日本語にする", "処理": "型を確認し、0 件は空文字、1 件はそのまま、2 件以上は最後の要素の前だけ「と」で連結する", "引数": {"items": "連結する文字列の list。要素は全て str"}, "戻り値": "連結した文字列。0 件なら空文字", "エラー": {"TypeError": "items が list でない、または要素に str 以外が混じる"}}
def join_list_text(items: list[str]) -> str:
    # 型を先に確認する（要素の位置も含めて検査する）
    _check_items(items)
    # 0 件は空文字、1 件は要素をそのまま返す
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    # 2 件以上は読点でつないだ前半に「と」と最後の要素を続ける
    return _join_head(items) + _LAST_SEPARATOR + items[-1]
