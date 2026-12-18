# 判断: CPU スレッド数は 1〜256 の int のみ受け付ける。範囲外は仕様どおり ValueError、bool を含む型違いは TypeError とする。


# {"責務": "CPU スレッド数を日本語の表示にする", "処理": "threads を 1〜256 の範囲で確認し、「CPU スレッド N」の形で返す", "引数": {"threads": "CPU スレッド数。1〜256 の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "threads が int でない（bool を含む）", "ValueError": "threads が 1 未満または 256 超"}}
def neo_cpu_threads_text(threads: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(threads, bool) or not isinstance(threads, int):
        raise TypeError("threads は int で指定してください")
    # 値の範囲を確認する
    if threads < 1 or threads > 256:
        raise ValueError("threads は 1〜256 の範囲である必要があります")
    return f"CPU スレッド {threads}"
