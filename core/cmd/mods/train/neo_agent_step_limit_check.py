# 判断: 手順数が上限を超えた時は問題を「手順の上限」一つにまとめる。範囲外と型違いは例外にする（bool は int として扱わない）。
# {"責務": "エージェントの手順数が上限以下かを確かめる", "処理": "steps と limit の型と範囲を確かめ、steps が limit を超えたら problems に「手順の上限」を入れる", "引数": {"steps": "エージェントの手順数（int、0 以上）", "limit": "手順の上限（int、1 以上）"}, "戻り値": "{\"ok\": 上限以下なら True, \"problems\": 問題の一覧（日本語の文字列）}", "エラー": {"TypeError": "steps または limit が int でない（bool を含む）", "ValueError": "steps が負、または limit が 1 未満"}}
def neo_agent_step_limit_check(steps: int, limit: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲を確認する
    if steps < 0:
        raise ValueError("steps は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限を超えたら問題に加える
    problems = []
    if steps > limit:
        problems.append("手順の上限")
    return {"ok": not problems, "problems": problems}
