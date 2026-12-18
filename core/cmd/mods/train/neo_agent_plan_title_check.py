# 判断: 純粋関数。副作用なし。
# 計画の名前の上限の文字数（120 字）
_TITLE_MAX_LENGTH = 120


# {"責務":"計画の名前が空白だけでなく、120 文字以下かを確認する","処理":"型を確認し、空白だけでないか、120 文字を超えていないかを調べ、問題を集めて返す","引数":{"title":"計画の名前（str）"},"戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":{"TypeError":"title が str でない時"}}
def neo_agent_plan_title_check(title: str) -> dict:
    # 型を先に確認する
    if not isinstance(title, str):
        raise TypeError("title は str で指定してください")
    # 問題を集める（空白だけと文字数超過は同時に起こりうる）
    problems = []
    if title.strip() == "":
        problems.append("計画の名前が空白だけ")
    if len(title) > _TITLE_MAX_LENGTH:
        problems.append("計画の名前が120文字を超えている")
    return {"ok": not problems, "problems": problems}
