# 判断: 純粋関数。副作用なし。

# {"責務":"エージェントの許可一覧が空でなく、重複が無いかを確認する","処理":"型を確認し、空なら問題に追加し、重複があれば問題に追加して結果を返す","引数":{"scopes":"許可の名前の一覧（各要素は str）"},"戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":{"TypeError":"scopes が list でない、または要素が str でない時"}}
def neo_agent_scope_list_check(scopes: list) -> dict:
    # 一覧の型を先に確認する
    if not isinstance(scopes, list):
        raise TypeError("scopes は list で指定してください")
    # 要素の型を確認する（bool を含め str 以外は拒否する）
    for item in scopes:
        if not isinstance(item, str):
            raise TypeError("scopes の要素は str で指定してください")
    problems = []
    # 空の一覧は許可が無いので問題にする
    if len(scopes) == 0:
        problems.append("許可の一覧が空")
    # 同じ名前が二つ以上あれば重複として問題にする
    if len(set(scopes)) != len(scopes):
        problems.append("許可の重複がある")
    return {"ok": len(problems) == 0, "problems": problems}
