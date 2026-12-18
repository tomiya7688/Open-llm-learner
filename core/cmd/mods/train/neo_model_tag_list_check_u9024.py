# 判断: 純粋関数。副作用なし。
# 要素の型は件数や空文字の検査より先に確認する。


# {"責務": "タグ一覧が 10 件以下で、空文字を含まないかを検査する", "処理": "要素がすべて str であることを確かめ、件数が 10 を超えるなら「タグが 10 件を超える」、空文字があるなら「空のタグがある」を problems に入れる", "引数": {"tags": "タグの一覧（list[str]）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "tags が list でない、または要素に str 以外がある"}}
def neo_model_tag_list_check_u9024(tags: list) -> dict:
    # 一覧の型を確認する
    if not isinstance(tags, list):
        raise TypeError("tags は list で指定してください")
    # 要素の型を確認する（件数や空文字の検査より先）
    for tag in tags:
        if not isinstance(tag, str):
            raise TypeError("tags の要素は str で指定してください")
    # 件数と空文字を検査して理由を集める
    problems = []
    if len(tags) > 10:
        problems.append("タグが 10 件を超える")
    if any(tag == "" for tag in tags):
        problems.append("空のタグがある")
    return {"ok": not problems, "problems": problems}
