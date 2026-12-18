# 判断: 純粋関数。副作用なし。道具の数が上限以下なら ok、超えたら problems に「道具が多すぎる」を入れる。


# {"責務": "エージェントの道具の数が上限以下かを検査する", "処理": "int 型を確認し、数が 0 以上、上限が 1 以上かを確かめてから、数と上限を比べる", "引数": {"tool_count": "道具の数（int、0 以上）", "limit": "道具の上限（int、1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。上限以下なら ok が True", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "数が負、または上限が 1 未満"}}
def neo_agent_tool_count_check(tool_count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    for name, value in (("tool_count", tool_count), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(name + " は int で指定してください")
    if tool_count < 0:
        raise ValueError("tool_count は 0 以上で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    # 上限を超えた時だけ問題を記録する
    problems = []
    if tool_count > limit:
        problems.append("道具が多すぎる")
    return {"ok": not problems, "problems": problems}
