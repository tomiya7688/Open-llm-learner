# 判断: 閾値は 0.0 以上 1.0 以下の数として扱う。bool は数値として扱わず TypeError とする。NaN は比較が偽になるため範囲外（ok:false）になる。
# {"責務": "閾値が 0.0 以上 1.0 以下かを検査する", "処理": "threshold が bool と数値以外なら TypeError を出し、範囲内なら ok:true、範囲外（NaN を含む）なら ok:false と問題文を返す", "引数": {"threshold": "閾値。int か float（bool は不可）"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "threshold が int か float でない、または bool"}}
def neo_threshold_check(threshold: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は数値で指定してください")
    # 0.0 以上 1.0 以下の範囲か確認する（NaN は比較が偽になり範囲外になる）
    if 0.0 <= threshold <= 1.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["閾値が範囲外"]}
