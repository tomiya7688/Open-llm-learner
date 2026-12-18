# 判断: 純粋関数。副作用なし。
_最小日数 = 1
_最大日数 = 30


# {"責務":"共有の期限日数が許容範囲か検査する","処理":"1 以上 30 以下なら ok にし、範囲外は problems に理由を入れる","引数":"days 期限（int、日）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"int 以外（bool を含む）は TypeError"}
def neo_chat_share_expiry_check(days):
    # bool は int の下位型だが、数値として扱わず拒否する
    if type(days) is not int:
        raise TypeError("days は int である必要があります")
    problems = []
    if not (_最小日数 <= days <= _最大日数):
        problems.append("days は 1 以上 30 以下である必要があります")
    return {"ok": not problems, "problems": problems}
