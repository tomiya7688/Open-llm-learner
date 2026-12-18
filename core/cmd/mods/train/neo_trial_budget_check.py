# 判断: 試行回数が上限以下なら ok、超えたら problems に一件だけ記録する。bool は整数として扱わず TypeError とする。


# {"責務": "試行回数が上限内かを確かめる", "処理": "試行回数が上限以下なら ok に true を返す。上限を超えたら problems に「試行の上限超過」を入れて false を返す", "引数": {"trials": "試行回数（int）。0 以上", "limit": "上限（int）。1 以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "trials または limit が int でない（bool を含む）", "ValueError": "trials が負、または limit が 0 以下"}}
def neo_trial_budget_check(trials: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(trials, bool) or not isinstance(trials, int):
        raise TypeError("trials は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if trials < 0:
        raise ValueError("trials は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限を超えた場合だけ問題を記録する
    if trials <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["試行の上限超過"]}
