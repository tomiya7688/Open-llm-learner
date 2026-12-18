# 判断: 純粋関数。副作用なし。
# {"責務": "同時実行数が上限以下かを検査する", "処理": "実行数が上限以下なら ok を true にし、超えたら problems に「同時実行数の上限超過」を入れる", "引数": {"running": "同時実行数（int 1 以上）", "limit": "上限（int 1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "running または limit が int でない（bool を含む）", "ValueError": "running または limit が 1 未満"}}
def concurrency_check(running: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(running, bool) or not isinstance(running, int):
        raise TypeError("running は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if running < 1:
        raise ValueError("running は 1 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら問題なし、超えたら理由を一件入れる
    if running <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["同時実行数の上限超過"]}
