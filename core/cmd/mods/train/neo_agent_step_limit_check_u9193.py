# 判断: 純粋関数。副作用なし。手数が上限未満なら ok、上限に達したら problems に「手数の上限に達した」を入れる。


# {"責務": "実行の手数が上限に達していないかを検査する", "処理": "int 型を確認し、手数が 0 以上、上限が 1 以上かを確かめてから、手数が上限未満かを比べる", "引数": {"steps": "実行の手数（int、0 以上）", "limit": "手数の上限（int、1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。手数が上限未満なら ok が True", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "手数が負、または上限が 1 未満"}}
def neo_agent_step_limit_check_u9193(steps: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    for name, value in (("steps", steps), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(name + " は int で指定してください")
    if steps < 0:
        raise ValueError("steps は 0 以上で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    # 上限に達した時点で問題を記録する（上限未満のみ ok）
    problems = []
    if steps >= limit:
        problems.append("手数の上限に達した")
    return {"ok": not problems, "problems": problems}
