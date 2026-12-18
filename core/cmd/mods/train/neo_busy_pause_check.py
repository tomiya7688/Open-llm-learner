# 判断: CPU 使用率が上限を超えた時だけ「混雑中のため一時停止」を問題とする。上限ちょうどは超えないので問題にしない。型違い（bool を含む）は TypeError、0〜100 の範囲外は ValueError とする。


# {"責務": "CPU 使用率が上限を超えているかを判定し、一時停止の要否を返す", "処理": "cpu_percent が limit を超えていれば problems に「混雑中のため一時停止」を入れる。問題が無ければ ok を True にする", "引数": {"cpu_percent": "CPU 使用率（%）。0 以上 100 以下の int", "limit": "一時停止の上限（%）。0 以上 100 以下の int"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題文の一覧}", "エラー": {"TypeError": "cpu_percent または limit が int でない（bool を含む）", "ValueError": "cpu_percent または limit が 0〜100 の範囲外"}}
def neo_busy_pause_check(cpu_percent: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(cpu_percent, bool) or not isinstance(cpu_percent, int):
        raise TypeError("cpu_percent は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if not 0 <= cpu_percent <= 100:
        raise ValueError("cpu_percent は 0 以上 100 以下である必要があります")
    if not 0 <= limit <= 100:
        raise ValueError("limit は 0 以上 100 以下である必要があります")
    # 上限を超えた時だけ問題にする
    problems = []
    if cpu_percent > limit:
        problems.append("混雑中のため一時停止")
    return {"ok": len(problems) == 0, "problems": problems}
