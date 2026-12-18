# 判断: 純粋関数。副作用なし。


# {"責務": "バッチの大きさ（int）を表示用の「バッチ N」の一行にする", "処理": "引数の型（bool を除く int）と 1 以上 4096 以下を確認し、「バッチ N」の文字列を作る", "引数": {"batch_size": "バッチの大きさの int。1 以上 4096 以下"}, "戻り値": "「バッチ N」の一行文字列", "エラー": {"TypeError": "batch_size が int でない（bool を含む）", "ValueError": "batch_size が 1 未満、または 4096 を超える"}}
def neo_train_batch_size_text(batch_size: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(batch_size, bool) or not isinstance(batch_size, int):
        raise TypeError("batch_size は int で指定してください")
    # 仕様の範囲（1 以上 4096 以下）を確認する
    if batch_size < 1 or batch_size > 4096:
        raise ValueError("batch_size は 1 以上 4096 以下である必要があります")
    return f"バッチ {batch_size}"
