# 判断: 純粋関数。副作用なし。再試行の回数が上限に達したかを確かめる。


# {"責務": "再試行の回数が上限未満かを判定する", "処理": "retry_count と limit の型を確認する。retry_count は 0 以上、limit は 1 以上に限る。retry_count が limit 未満なら ok、limit 以上なら「再試行の上限に達した」を problems に入れる", "引数": {"retry_count": "これまでの再試行の回数（int、0 以上）", "limit": "再試行の上限（int、1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "retry_count または limit が int でない（bool を含む）", "ValueError": "retry_count が負、または limit が 1 未満"}}
def neo_error_retry_check(retry_count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(retry_count, bool) or not isinstance(retry_count, int):
        raise TypeError("retry_count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲外の値は判定の意味がないので拒否する
    if retry_count < 0:
        raise ValueError("retry_count は 0 以上で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    # 上限未満なら再試行できる。上限に達していれば問題として返す
    if retry_count < limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["再試行の上限に達した"]}
