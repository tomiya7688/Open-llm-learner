# 判断: 時間は 1 時間以上なら「時間と分」、それ未満は「分と秒」で表す。秒の部分は常に 60 未満にし、負の値は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "秒数を日本語の経過時間の文字列にする", "処理": "秒を時・分・秒に分け、1 時間以上なら「N 時間 M 分」、1 分以上なら「M 分 S 秒」、それ未満なら「S 秒」で返す", "引数": {"seconds": "秒数。0 以上の int（bool は不可）"}, "戻り値": "例 「1 分 30 秒」「2 時間 5 分」の文字列", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負"}, "補足": "1 時間以上では秒を省く"}
def neo_duration_seconds_text(seconds: int) -> str:
    # 型と範囲を確認する（bool は int として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 時・分・秒に分ける（秒の部分は 60 未満になる）
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours > 0:
        return f"{hours} 時間 {minutes} 分"
    if minutes > 0:
        return f"{minutes} 分 {secs} 秒"
    return f"{secs} 秒"
