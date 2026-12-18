# 判断: 純粋関数。副作用なし。項目名が空でなく重複が無ければ ok、違えば理由を problems に入れる。


# {"責務":"データの項目名一覧が空でなく重複も無いかを判定する","処理":"list 型と各要素の str 型を確認し、空と重複を調べて ok と problems を作る","引数":{"names":"項目名の一覧（list[str]）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":{"TypeError":"names が list でない、または要素が str でない（bool を含む）"}}
def neo_data_schema_check(names: list[str]) -> dict:
    # 型を先に確認する（list 以外と、str 以外の要素を受け付けない）
    if not isinstance(names, list):
        raise TypeError("names は list[str] で指定してください")
    for name in names:
        if isinstance(name, bool) or not isinstance(name, str):
            raise TypeError("項目名は str で指定してください")
    problems = []
    # 空の一覧は項目が無いので問題にする
    if len(names) == 0:
        problems.append("項目名が空")
    # 重複は集合の大きさの差で調べる
    if len(set(names)) != len(names):
        problems.append("項目名が重複")
    return {"ok": len(problems) == 0, "problems": problems}
