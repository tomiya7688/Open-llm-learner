# 判断: タイムアウト秒数は int のみ受け付け、bool は数値として扱わない。1 未満は ValueError とする。


# {"責務": "ツールのタイムアウト秒数を日本語の表示文字列にする", "処理": "秒数の型と範囲を確認し、「タイムアウト N 秒」の形で返す", "引数": {"seconds": "タイムアウト秒数。1 以上の int"}, "戻り値": "「タイムアウト N 秒」形式の文字列", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が 1 未満"}}
def neo_tool_timeout_label(seconds: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 範囲を確認する
    if seconds < 1:
        raise ValueError("seconds は 1 以上である必要があります")
    return f"タイムアウト {seconds} 秒"
