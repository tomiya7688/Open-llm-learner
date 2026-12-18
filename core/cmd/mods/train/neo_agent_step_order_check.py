# 判断: 純粋関数。副作用なし。


# {"責務":"手順の番号の並びが 1 から始まる連番かを確かめる","処理":"list 型と各要素の int 型を確認し、先頭から順に 1, 2, 3, ... と並んでいるかを調べ、外れた位置を問題の一覧に入れる。空の並びは問題なし","引数":{"orders":"手順の番号の並び（list of int）"},"戻り値":{"ok":"問題がなければ true（bool）","problems":"問題の説明の一覧（list of str）"},"エラー":{"TypeError":"引数が list でない、または要素が int でない（bool を含む）"}}
def neo_agent_step_order_check(orders: list) -> dict:
    # 並びの型を先に確認する
    if not isinstance(orders, list):
        raise TypeError("orders は list で指定してください")
    # 各要素の型を確認する（bool は int として扱わない）
    for index, value in enumerate(orders):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"orders の {index} 番目は int で指定してください")
    problems = []
    # 各位置の番号が「位置 + 1」と一致するかを調べる
    for index, value in enumerate(orders):
        expected = index + 1
        if value != expected:
            problems.append(f"{index} 番目の番号は {expected} であるべきですが {value} です")
    return {"ok": not problems, "problems": problems}
