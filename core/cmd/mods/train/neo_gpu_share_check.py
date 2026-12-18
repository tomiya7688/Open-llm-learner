# 判断: 純粋関数。副作用なし。


# {"責務": "GPU の使用率の上限が許される範囲にあるかを確かめる", "処理": "0.1 以上 1.0 以下なら ok、範囲外（nan を含む）なら problems に理由を入れる", "引数": {"share": "GPU の使用率の上限。float または int"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。範囲内なら ok は True", "エラー": {"TypeError": "share が数値でない、または bool である"}}
def neo_gpu_share_check(share: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(share, bool) or not isinstance(share, (int, float)):
        raise TypeError("share は数値で指定してください")
    problems = []
    # nan は比較が偽になるため、範囲内の条件で判定すると範囲外として扱われる
    if not (0.1 <= share <= 1.0):
        problems.append("GPU 使用率の上限が範囲外")
    return {"ok": not problems, "problems": problems}
