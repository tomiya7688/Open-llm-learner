# 判断: 速度は float を基本とし、int も数値として受け付ける。bool は数値として扱わない。NaN は範囲外（比較が偽）として problems に入れる。


# {"責務": "読み上げ速度が許容範囲かを検査する", "処理": "速度が 0.5 以上 2.0 以下なら ok を True にし、外れたら problems に「速度の範囲外」を入れる", "引数": {"rate": "読み上げ速度（float。int も可）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "rate が数値でない（bool を含む）"}}
def neo_speech_rate_check(rate: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate は数値で指定してください")
    # 範囲内なら問題なし。NaN は比較が偽になるため範囲外になる
    if 0.5 <= rate <= 2.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["速度の範囲外"]}
