# 判断: 文脈長は 1 以上かつ学習時の最大長以下なら適合とする。範囲外は例外にせず problems を返す。bool は整数として扱わず TypeError とする。


# {"責務": {"context_fit_check": "文脈長が 1 以上かつ学習時の最大長以下かを確かめ、{ok, problems} の形で返す"}, "処理": ["context_len と max_len の型を確かめる（bool を含む）", "context_len が 1 以上かつ max_len 以下か確かめる", "適合なら problems を空にし、外れていれば範囲外の問題を 1 件入れて返す"], "引数": {"context_len": "文脈長の int（bool 不可）", "max_len": "学習時の最大長の int（bool 不可）"}, "戻り値": {"辞書": "{\"ok\": bool, \"problems\": list[str]} の形の検査結果"}, "エラー": {"TypeError": "context_len または max_len が int でない（bool を含む）"}}
def context_fit_check(context_len: int, max_len: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(context_len, bool) or not isinstance(context_len, int):
        raise TypeError("context_len は int で指定してください")
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise TypeError("max_len は int で指定してください")
    # 文脈長が 1 以上かつ最大長以下なら適合とする
    if 1 <= context_len <= max_len:
        return {"ok": True, "problems": []}
    # 外れていれば問題を 1 件入れて返す
    return {"ok": False, "problems": ["文脈長が範囲外"]}
