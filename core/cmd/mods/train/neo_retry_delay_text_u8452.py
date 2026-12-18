# 判断: 待ち秒数は 2 の冪を 60 秒で頭打ちにする。試行回数は int（bool を除く）のみ受け付け、負の値は ValueError とする。


# {"責務": "再試行までの待ち秒数を日本語の一行にする", "処理": "試行回数 attempt から min(2 の attempt 乗, 60) を求め、「N 秒後に再試行」の形で返す", "引数": {"attempt": "試行回数。0 以上の int（bool を除く）"}, "戻り値": "「N 秒後に再試行」の形式の文字列", "エラー": {"TypeError": "attempt が int でない、または bool", "ValueError": "attempt が負"}}
def neo_retry_delay_text_u8452(attempt: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt は int で指定してください")
    # 負の試行回数は意味を持たないため拒否する
    if attempt < 0:
        raise ValueError("attempt は 0 以上である必要があります")
    # 2 の 6 乗は 64 で 60 を超えるため、6 以上は上限の 60 秒にする（巨大な冪の計算を避ける）
    if attempt >= 6:
        delay = 60
    else:
        delay = min(2 ** attempt, 60)
    return f"{delay} 秒後に再試行"
