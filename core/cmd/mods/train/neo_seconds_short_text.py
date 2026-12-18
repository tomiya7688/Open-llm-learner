# 判断: 純粋関数。副作用なし。


# {"責務": "秒数を短い日本語の表示にする", "処理": "seconds が 60 未満なら「N 秒」、60 以上なら「M 分 S 秒」の文字列にする", "引数": {"seconds": "秒。0 以上の int（bool は不可）"}, "戻り値": "「N 秒」または「M 分 S 秒」形式の文字列", "エラー": {"TypeError": "seconds が int でない、または bool", "ValueError": "seconds が負"}}
def neo_seconds_short_text(seconds: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 範囲を確認する
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 60 秒未満はそのまま秒で表示する
    if seconds < 60:
        return f"{seconds} 秒"
    # 60 秒以上は分と秒に分けて表示する
    minutes, rest = divmod(seconds, 60)
    return f"{minutes} 分 {rest} 秒"
