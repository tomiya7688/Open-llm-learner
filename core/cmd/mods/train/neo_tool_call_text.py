# 判断: 回数は 0 以上の int のみ受け付ける。bool は int の一種だが数として扱わないため TypeError にし、負の値は ValueError とする。


# {"責務": "ツール呼び出し回数を日本語の一行にする", "処理": "count が 0 以上の int であることを確認し、「ツール呼び出し N 回」の形の文字列にする", "引数": {"count": "ツール呼び出し回数。0 以上の int（bool 不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない、または bool である", "ValueError": "count が負である"}}
def tool_call_text(count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 「ツール呼び出し N 回」の形に整える
    return f"ツール呼び出し {count} 回"
