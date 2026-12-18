# 判断: 純粋関数。副作用なし。道具の実行秒が上限以下なら ok、超えたら problems に「実行時間が長すぎる」を入れる。


# {"責務": "道具の実行秒が上限以下かを検査する", "処理": "float 型を確認し、実行秒と上限が 0 より大きいかを確かめてから、実行秒が上限以下かを比べる", "引数": {"seconds": "道具の実行の秒（float、0 より大きい）", "limit": "実行の秒の上限（float、0 より大きい）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。上限以下なら ok が True", "エラー": {"TypeError": "引数が float でない（bool と int を含む）", "ValueError": "実行秒または上限が 0 以下"}}
def neo_agent_timeout_check(seconds: float, limit: float) -> dict:
    # 型を先に確認する（float 以外は受け付けない）
    for name, value in (("seconds", seconds), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, float):
            raise TypeError(name + " は float で指定してください")
    if seconds <= 0.0:
        raise ValueError("seconds は 0 より大きく指定してください")
    if limit <= 0.0:
        raise ValueError("limit は 0 より大きく指定してください")
    # 上限を超えた時だけ問題を記録する
    problems = []
    if seconds > limit:
        problems.append("実行時間が長すぎる")
    return {"ok": not problems, "problems": problems}
