# 判断: 純粋関数。副作用なし。
# 処理は空文字と重複の確認だけで、外部の状態は見ない。


# {"責務": "特殊記号の並びに空文字と重複が無いかを検査する", "処理": "空文字の有無と重複の有無を確かめ、問題の理由を problems に入れる", "引数": {"tokens": "特殊記号の一覧（list[str]）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}。問題が無ければ ok は True で problems は空", "エラー": {"TypeError": "tokens が list でない、または要素が str でない"}}
def special_token_check(tokens: list[str]) -> dict:
    # 型を先に確認する（list 以外と str 以外の要素は受け付けない）
    if not isinstance(tokens, list):
        raise TypeError("tokens は list で指定してください")
    for token in tokens:
        if not isinstance(token, str):
            raise TypeError("tokens の要素は str で指定してください")
    problems = []
    # 空文字が含まれるかを確かめる
    if "" in tokens:
        problems.append("空文字の特殊記号がある")
    # 重複が含まれるかを確かめる
    if len(set(tokens)) != len(tokens):
        problems.append("特殊記号が重複している")
    return {"ok": not problems, "problems": problems}
