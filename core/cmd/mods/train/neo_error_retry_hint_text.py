# 判断: 再試行可否は bool のみで判定する。bool 以外（int の 1 なども含む）は数値と同様に扱わず TypeError とする。


# {"責務": "エラーの再試行可否から利用者向けのヒント文を選ぶ", "処理": "retryable が True なら「もう一度試してください」、False なら「設定を見直してください」を返す", "引数": {"retryable": "再試行できるなら True、できないなら False の bool"}, "戻り値": "ヒント文の文字列", "エラー": {"TypeError": "retryable が bool でない"}}
def neo_error_retry_hint_text(retryable: bool) -> str:
    # 型を先に確認する（1 や 0 の int は bool として扱わない）
    if not isinstance(retryable, bool):
        raise TypeError("retryable は bool で指定してください")
    # 再試行できる場合と、設定の見直しが必要な場合で文を分ける
    if retryable:
        return "もう一度試してください"
    return "設定を見直してください"
