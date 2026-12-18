# 判断: 純粋関数。副作用なし。
_許可 = ("good", "bad", "none")


# {"責務":"反応コードが許可された値か検査する","処理":"good・bad・none のいずれかなら ok にし、それ以外は problems に理由を入れる","引数":"reaction 反応（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"str 以外は TypeError"}
def neo_chat_reaction_check(reaction):
    # 型違いは検査結果ではなく例外として扱う
    if type(reaction) is not str:
        raise TypeError("reaction は str である必要があります")
    problems = []
    if reaction not in _許可:
        problems.append("reaction は good・bad・none のいずれかである必要があります")
    return {"ok": not problems, "problems": problems}
