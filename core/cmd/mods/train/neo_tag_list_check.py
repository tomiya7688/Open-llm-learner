# 判断: 件数と各要素の長さが範囲内なら合格とする。範囲外は問題文を一件返す（例外にしない）。list 以外・要素が str でない場合は TypeError とする。


# {"責務": "タグ一覧が件数と文字数の範囲内かを検査する", "処理": "件数が 1 以上 20 以下で、各要素の長さが 1 以上 32 以下なら合格。どちらか外れたら不合格にする", "引数": {"tags": "タグの list。各要素は str"}, "戻り値": "{\"ok\": bool, \"problems\": list} の辞書", "エラー": {"TypeError": "tags が list でない、または要素が str でない"}}
def neo_tag_list_check(tags: list) -> dict:
    # 型を先に確認する
    if not isinstance(tags, list):
        raise TypeError("tags は list で指定してください")
    if any(not isinstance(tag, str) for tag in tags):
        raise TypeError("タグの要素は str で指定してください")
    # 件数と各要素の長さを確認する
    count_ok = 1 <= len(tags) <= 20
    length_ok = all(1 <= len(tag) <= 32 for tag in tags)
    if count_ok and length_ok:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["タグの件数か長さが範囲外"]}
