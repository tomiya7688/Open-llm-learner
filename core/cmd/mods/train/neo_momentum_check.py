# 判断: 純粋関数。副作用なし。
# {"責務": "運動量（momentum）が 0.0 以上 0.99 以下かを検査する", "処理": "momentum の型を確かめ、0.0 以上 0.99 以下なら ok:true、外れた値や NaN なら ok:false と「運動量が範囲外」を返す", "引数": {"momentum": "運動量。float（int も可、bool は不可）"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "momentum が数値でない、または bool である"}}
def neo_momentum_check(momentum: float) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(momentum, bool) or not isinstance(momentum, (int, float)):
        raise TypeError("momentum は数値で指定してください")
    # 0.0 以上 0.99 以下なら ok とする（NaN は比較が偽になるため範囲外になる）
    if 0.0 <= momentum <= 0.99:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["運動量が範囲外"]}
