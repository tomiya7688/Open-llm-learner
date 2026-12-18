# 判断: 試行回数と上限は範囲外の入力を仕様どおり ValueError にする。上限に達しているかは検査結果として {"ok","problems"} で返す。型違い（bool を含む）は TypeError にする。


# {"責務": "再試行の試行回数が上限に達していないかを検査する", "処理": "型と範囲を先に確認し、試行回数が上限未満なら ok、以上なら「再試行の上限に達した」を problems に入れて返す", "引数": {"attempts": "これまでの試行回数。0 以上の int", "limit": "再試行の上限。1 以上の int"}, "戻り値": {"ok": "上限未満なら True", "problems": "問題の一覧（ok のときは空）"}, "エラー": {"TypeError": "attempts または limit が int でない（bool を含む）", "ValueError": "attempts が負、または limit が 1 未満"}}
def neo_retry_budget_check(attempts: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(attempts, bool) or not isinstance(attempts, int):
        raise TypeError("attempts は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if attempts < 0:
        raise ValueError("attempts は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 試行回数が上限未満なら再試行できる
    if attempts < limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["再試行の上限に達した"]}
