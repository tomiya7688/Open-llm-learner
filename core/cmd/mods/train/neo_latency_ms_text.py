# 判断: 純粋関数。副作用なし。


# {"責務": "応答までの時間をミリ秒から小数 1 桁の「秒」の表示にする", "処理": "latency_ms を 1000 で割って小数 1 桁に四捨五入（.5 は切上げ）し、「N.N 秒」の形で返す", "引数": {"latency_ms": "応答までの時間（ミリ秒）。0 以上の int"}, "戻り値": "表示用の str（例: 1.5 秒）", "エラー": {"TypeError": "latency_ms が int でない（bool を含む）", "ValueError": "latency_ms が負"}}
def neo_latency_ms_text(latency_ms: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(latency_ms, bool) or not isinstance(latency_ms, int):
        raise TypeError("latency_ms は int で指定してください")
    # 値の範囲を確認する
    if latency_ms < 0:
        raise ValueError("latency_ms は 0 以上である必要があります")
    # 小数 1 桁（十分の一秒）の単位に整数だけで四捨五入する
    # 1 十分の一秒は 100 ミリ秒。(ms + 50) // 100 で .5 を切り上げる
    tenths = (latency_ms + 50) // 100
    return f"{tenths // 10}.{tenths % 10} 秒"
