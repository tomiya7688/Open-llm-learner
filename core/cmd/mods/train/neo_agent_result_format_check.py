# 判断: 純粋関数。副作用なし。
"""結果の形式が許可された値かを判定する純粋関数。"""

# 許可する結果の形式
_ALLOWED = ("text", "json", "list")


# {"責務":"結果の形式が許可された値かを判定する","処理":"text・json・list なら ok、それ以外は problems に理由を入れて返す","引数":"fmt（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の dict","エラー":"str 以外は TypeError"}
def neo_agent_result_format_check(fmt):
    # 型違いを先に拒否する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str である必要があります")
    problems = []
    if fmt not in _ALLOWED:
        problems.append(f"結果の形式 {fmt} は許可されていません（text・json・list のいずれか）")
    return {"ok": not problems, "problems": problems}
