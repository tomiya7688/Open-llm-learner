# 判断: 純粋関数。副作用なし。
"""道具の引数の数が上限以下かを判定する純粋関数。"""


# {"責務":"道具の引数の数が上限以下かを判定する","処理":"引数の数が上限以下なら ok、超えたら problems に理由を入れて返す","引数":"count（int、0以上の引数の数）、limit（int、1以上の上限）","戻り値":"{\"ok\": bool, \"problems\": [str]} の dict","エラー":"型違い（bool を含む）は TypeError、範囲外（count が0未満、limit が1未満）は ValueError"}
def neo_agent_tool_arg_count_check(count, limit):
    # 型と範囲を先に確かめる（bool は int として扱わない）
    _check_int(count, "count", 0)
    _check_int(limit, "limit", 1)
    problems = []
    if count > limit:
        problems.append(f"引数の数 {count} 個が上限 {limit} 個を超えています")
    return {"ok": not problems, "problems": problems}


def _check_int(value, name, minimum):
    # 型違いは TypeError、下限未満は ValueError にする
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上である必要があります")
