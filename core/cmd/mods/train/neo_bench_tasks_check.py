# 判断: 純粋関数。副作用なし。


# {"責務":"課題の一覧が空でなく重複が無いかを確かめる","処理":"型を確認し、空と重複をそれぞれ problems に積んで ok を決める","引数":{"tasks":"課題名の一覧（list[str]）"},"戻り値":"ok と problems を持つ判定の辞書","エラー":{"TypeError":"tasks が list でない、または要素が str でない"}}
def neo_bench_tasks_check(tasks: list[str]) -> dict:
    # 一覧の型を先に確認する
    if not isinstance(tasks, list):
        raise TypeError("tasks は list で指定してください")
    # 要素がすべて str であることを確認する
    for task in tasks:
        if not isinstance(task, str):
            raise TypeError("tasks の要素は str で指定してください")
    problems = []
    # 空の一覧は課題が無いので問題にする
    if len(tasks) == 0:
        problems.append("課題が空")
    # 同じ名前が二度あれば重複として問題にする
    if len(set(tasks)) != len(tasks):
        problems.append("課題に重複がある")
    return {"ok": not problems, "problems": problems}
