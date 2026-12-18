# 判断: CPU 使用の上限は int のみ受け付け、bool は整数として扱わない。範囲外は例外にせず problems に入れて ok を False にする。


# {"責務": "CPU 使用の上限が使える範囲にあるかを確認する", "処理": "上限の型を確認し、1〜100 なら ok、範囲外なら problems に CPU 上限の範囲外を入れる", "引数": {"limit": "CPU 使用の上限（%）。int"}, "戻り値": "{\"ok\": 範囲内なら True, \"problems\": 問題の一覧}", "エラー": {"TypeError": "limit が int でない（bool を含む）"}}
def neo_cpu_share_check(limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 範囲外は problems に入れて返す
    problems = []
    if not 1 <= limit <= 100:
        problems.append("CPU 上限の範囲外")
    return {"ok": not problems, "problems": problems}
