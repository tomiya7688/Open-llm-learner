# 判断: 表示時間は 1.0 以上 10.0 以下を ok とする。範囲外は ValueError にせず problems で返す。bool は数値として扱わず TypeError とする。


# {"責務": "通知の表示時間が許容範囲にあるかを検査する", "処理": "seconds が 1.0 以上 10.0 以下なら ok、範囲外なら problems に「表示時間の範囲外」を入れて返す", "引数": {"seconds": "表示時間（秒）。int または float"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "seconds が数値でない（bool を含む）"}}
def neo_toast_duration_check(seconds: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は数値で指定してください")
    # 1.0 以上 10.0 以下を許容する（NaN は比較が偽になるため範囲外になる）
    if 1.0 <= seconds <= 10.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["表示時間の範囲外"]}
