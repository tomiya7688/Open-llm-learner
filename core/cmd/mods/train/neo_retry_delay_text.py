# 判断: 待ち秒は 2 の累乗（1, 2, 4, ...）とする。再試行回数の上限は仕様に無いため指数の計算をそのまま使う。負は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "再試行回数から待ち秒の表示を作る", "処理": "2 の attempt 乗を待ち秒として求め、「N 秒後に再試行」の一行にする", "引数": {"attempt": "再試行回数（0 以上の int）。0 の時は 1 秒"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "attempt が int でない（bool を含む）", "ValueError": "attempt が負"}}
def retry_delay_text(attempt: int) -> str:
    # 型を先に確認する
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt は int で指定してください")
    # 範囲を確認する
    if attempt < 0:
        raise ValueError("attempt は 0 以上である必要があります")
    # 2 の累乗で待ち秒を求める
    seconds = 2 ** attempt
    return f"{seconds} 秒後に再試行"
