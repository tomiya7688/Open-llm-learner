# 判断: 純粋関数。副作用なし。

# 再生成の回数として許される下限と上限
_REGEN_MIN = 0
_REGEN_MAX = 20


# {"責務": "再生成の回数が上限内かを検査する", "処理": "型を検査し、0 以上 20 以下なら ok、範囲外は problems に理由を入れる", "引数": {"count": "再生成の回数（int）"}, "戻り値": "ok（bool）と problems（list）を持つ辞書", "エラー": {"TypeError": "count が int でない（bool も含む）"}}
def neo_chat_regen_count_check(count: int) -> dict:
    # bool は int の一種だが回数としては扱わないので拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("再生成の回数は int で指定してください")
    # 範囲外は問題として集める
    problems = []
    if count < _REGEN_MIN or count > _REGEN_MAX:
        problems.append("再生成の回数は 0 以上 20 以下にしてください")
    return {"ok": not problems, "problems": problems}
