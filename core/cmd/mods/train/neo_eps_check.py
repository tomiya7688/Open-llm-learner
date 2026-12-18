# 判断: 純粋関数。副作用なし。
# {"責務": "数値の下駄（eps）が 0 より大きく 1e-3 以下かを検査する", "処理": "eps の型を確かめ、0 より大きく 1e-3 以下なら ok:true、外れた値や NaN なら ok:false と「下駄の値が範囲外」を返す", "引数": {"eps": "数値の下駄。float（int も可、bool は不可）"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "eps が数値でない、または bool である"}}
def neo_eps_check(eps: float) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(eps, bool) or not isinstance(eps, (int, float)):
        raise TypeError("eps は数値で指定してください")
    # 0 より大きく 1e-3 以下なら ok とする（NaN は比較が偽になるため範囲外になる）
    if 0 < eps <= 1e-3:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["下駄の値が範囲外"]}
