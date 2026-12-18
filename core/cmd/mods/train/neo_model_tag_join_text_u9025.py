# 判断: 純粋関数。副作用なし。
# 要素は「、」で結ぶだけで、区切り文字の中身は検査しない。


# {"責務": "タグ一覧を「、」で結んだ表示用文字列にする", "処理": "一覧が空なら「タグ: なし」を返す。空でなければ要素に空文字がないことを確かめ、「、」で結んで「タグ: a、b」の形にする", "引数": {"tags": "タグの一覧（list[str]、空の要素なし）"}, "戻り値": "「タグ: a、b」または「タグ: なし」の文字列", "エラー": {"TypeError": "tags が list でない、または要素に str 以外がある", "ValueError": "要素に空文字がある"}}
def neo_model_tag_join_text_u9025(tags: list) -> str:
    # 一覧の型を確認する
    if not isinstance(tags, list):
        raise TypeError("tags は list で指定してください")
    # 要素の型を確認する
    for tag in tags:
        if not isinstance(tag, str):
            raise TypeError("tags の要素は str で指定してください")
    # 空の一覧は「なし」と表示する
    if not tags:
        return "タグ: なし"
    # 空文字の要素は表示できないため ValueError にする
    if any(tag == "" for tag in tags):
        raise ValueError("tags に空文字の要素を含めることはできません")
    return "タグ: " + "、".join(tags)
