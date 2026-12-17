# 判断: スレッド数は 1 以上 128 以下を妥当とし、範囲外は ok を偽にする。型違い（bool を含む）は TypeError とする。


# {"責務": "CPU のスレッド数が許容範囲内かを判定する", "処理": "threads が 1 以上 128 以下なら ok にし、外れていれば問題を一件入れて返す", "引数": {"threads": "スレッド数。int"}, "戻り値": "{ok, problems} の dict。ok が真なら problems は空", "エラー": {"TypeError": "threads が int でない（bool を含む）"}}
def cpu_threads_check(threads: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(threads, bool) or not isinstance(threads, int):
        raise TypeError("threads は int で指定してください")
    # 許容範囲は 1 以上 128 以下とする
    if 1 <= threads <= 128:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["スレッド数が範囲外"]}
