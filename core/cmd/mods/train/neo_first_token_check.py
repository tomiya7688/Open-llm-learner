# 判断: 純粋関数。副作用なし。


# {"責務": "最初の 1 文字までの時間が上限以下かを確かめる", "処理": "first_token_ms が limit_ms 以下なら ok にし、超えたら problems に「応答が遅い」を入れて返す", "引数": {"first_token_ms": "最初の 1 文字までの時間（ミリ秒）。0 以上の int", "limit_ms": "上限（ミリ秒）。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の dict", "エラー": {"TypeError": "どちらかの引数が int でない（bool を含む）", "ValueError": "first_token_ms が負、または limit_ms が 1 未満"}}
def neo_first_token_check(first_token_ms: int, limit_ms: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(first_token_ms, bool) or not isinstance(first_token_ms, int):
        raise TypeError("first_token_ms は int で指定してください")
    if isinstance(limit_ms, bool) or not isinstance(limit_ms, int):
        raise TypeError("limit_ms は int で指定してください")
    # 値の範囲を確認する
    if first_token_ms < 0:
        raise ValueError("first_token_ms は 0 以上である必要があります")
    if limit_ms < 1:
        raise ValueError("limit_ms は 1 以上である必要があります")
    # 上限以下なら ok、超えたら問題として記録する
    if first_token_ms <= limit_ms:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["応答が遅い"]}
