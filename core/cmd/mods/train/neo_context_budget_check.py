# 判断: 上限の 0.8 倍は整数の掛け算（used * 5 <= limit * 4）で比べ、浮動小数の誤差を避ける。bool・非 int は拒否する。
# 超えた時だけ problems に「文脈の上限に近い」を入れる。


# {"責務": "文脈の使用量が上限の 0.8 倍以下かを判定する", "処理": "used が limit の 0.8 倍以下なら ok、超えたら problems に「文脈の上限に近い」を入れて返す", "引数": {"used": "文脈の使用量（トークン）。0 以上の int", "limit": "文脈の上限（トークン）。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "used または limit が int でない（bool を含む）", "ValueError": "used が負、または limit が 1 未満"}}
def neo_context_budget_check(used: int, limit: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(used, bool) or not isinstance(used, int):
        raise TypeError("used は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 0.8 倍以下を整数の比較で判定する（used <= limit * 0.8 と同じ意味）
    if used * 5 <= limit * 4:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文脈の上限に近い"]}
