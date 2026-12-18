# 判断: 譲る秒数は int の 0 以上のみ受け付ける。0 は「譲らない」、1 以上は「N 秒だけ譲る」とする。bool は数値として扱わず TypeError、負は ValueError とする。


# {"責務": "譲る秒数を日本語の一行にする", "処理": "seconds が 0 なら「譲らない」、1 以上なら「N 秒だけ譲る」を返す", "引数": {"seconds": "譲る秒数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負"}}
def neo_yield_seconds_text(seconds: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 範囲を確認する
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 0 は譲らないことを表す
    if seconds == 0:
        return "譲らない"
    return f"{seconds} 秒だけ譲る"
