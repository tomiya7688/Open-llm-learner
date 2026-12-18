# 判断: 純粋関数。副作用なし。
# {"責務": "サンプルの重みが 0 より大きく 10 以下かを判定する", "処理": "重みの型を確認し、0 より大きく 10 以下なら ok、外れたら problems に「重みが範囲外」を入れる", "引数": {"weight": "重み（float 0 以上）。int も可、bool は不可"}, "戻り値": "ok（bool）と problems（list）を持つ辞書", "エラー": {"TypeError": "weight が数値でない、または bool"}, "補足": "範囲外は ValueError にせず problems で返す"}
def sample_weight_check(weight: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(weight, bool) or not isinstance(weight, (int, float)):
        raise TypeError("weight は数値で指定してください")
    # 0 より大きく 10 以下なら範囲内
    problems = []
    if not (0 < weight <= 10):
        problems.append("重みが範囲外")
    return {"ok": len(problems) == 0, "problems": problems}
