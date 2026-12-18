# 判断: 純粋関数。副作用なし。
# {"責務":"エージェントの再試行の回数が上限に達していないかを確かめる","処理":"count と limit の型と範囲を確かめ、count が limit 以上なら問題「再試行の上限」を入れる","引数":"count は再試行の回数（int、0 以上）、limit は上限（int、0 以上）","戻り値":"{\"ok\": 上限未満なら True, \"problems\": 問題の一覧（日本語の文字列）}","エラー":"型が違う（bool を含む）時は TypeError。count または limit が負の時は ValueError"}
def neo_agent_retry_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する（0 は有効な値）
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 0:
        raise ValueError("limit は 0 以上である必要があります")
    # 上限に達したら問題に加える（未満なら ok）
    problems = []
    if count >= limit:
        problems.append("再試行の上限")
    return {"ok": not problems, "problems": problems}
