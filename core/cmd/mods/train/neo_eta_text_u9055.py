# 判断: 純粋関数。副作用なし。


# {"責務":"残りの秒を「約 N 分」などの表示用の文字列にする","処理":"型と範囲を確かめ、60 秒未満は「1 分未満」、1 時間未満は分、それ以上は時間と分に分けて文字列を作る","引数":{"seconds":"残りの秒（int 0 以上）"},"戻り値":"残り時間の表示文字列","エラー":{"TypeError":"seconds が int でない（bool を含む）","ValueError":"seconds が負の数"}}
def neo_eta_text_u9055(seconds: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 残りの秒は 0 以上である必要がある
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 60 秒未満は「1 分未満」と表す
    if seconds < 60:
        return "1 分未満"
    # 分単位に切り捨てる
    minutes = seconds // 60
    if minutes < 60:
        return f"約 {minutes} 分"
    # 1 時間以上は時間と分に分ける
    hours, rest = divmod(minutes, 60)
    return f"約 {hours} 時間 {rest} 分"
