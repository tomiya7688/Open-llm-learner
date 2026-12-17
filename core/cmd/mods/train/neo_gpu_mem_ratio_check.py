# 判断: 使用量は 0 以上かつ総量以下、総量は正であることを求める。負の使用量は不正な値として扱い、型違い（bool を含む）は TypeError とする。


# {"責務": "GPU メモリの使用量と総量の組が妥当かを判定する", "処理": "使用量が 0 以上で総量以下、かつ総量が正なら ok にし、外れていれば問題を一件入れて返す", "引数": {"used_bytes": "使用量（バイト）。int", "total_bytes": "総量（バイト）。int"}, "戻り値": "{ok, problems} の dict。ok が真なら problems は空", "エラー": {"TypeError": "used_bytes または total_bytes が int でない（bool を含む）"}}
def gpu_mem_ratio_check(used_bytes: int, total_bytes: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(used_bytes, bool) or not isinstance(used_bytes, int):
        raise TypeError("used_bytes は int で指定してください")
    if isinstance(total_bytes, bool) or not isinstance(total_bytes, int):
        raise TypeError("total_bytes は int で指定してください")
    # 使用量と総量の関係を確認する
    if 0 <= used_bytes <= total_bytes and total_bytes > 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["GPU メモリの値が不正"]}
