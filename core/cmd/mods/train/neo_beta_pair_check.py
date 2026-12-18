# 判断: 純粋関数。副作用なし。
# {"責務": "ベータの組が 2 件で、各値が 0 以上 1 未満かを判定する", "処理": "list であることと 2 件であることを確認し、各値の型を確認してから、範囲外があれば problems に「ベータが範囲外」を入れる", "引数": {"betas": "ベータの組（list[float]、2 件）。各値は int・float、bool は不可"}, "戻り値": "ok（bool）と problems（list）を持つ辞書", "エラー": {"TypeError": "betas が list でない、または要素が数値でない（bool を含む）", "ValueError": "betas の件数が 2 件でない"}, "補足": "件数の誤りは構造の誤りとして ValueError、値の範囲外は problems で返す"}
def beta_pair_check(betas: list) -> dict:
    # 型と件数を先に確認する
    if not isinstance(betas, list):
        raise TypeError("betas は list で指定してください")
    if len(betas) != 2:
        raise ValueError("betas は 2 件で指定してください")
    for value in betas:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("betas の要素は数値で指定してください")
    # 各値が 0 以上 1 未満なら範囲内（NaN は比較が偽になるため範囲外になる）
    problems = []
    if not all(0 <= value < 1 for value in betas):
        problems.append("ベータが範囲外")
    return {"ok": len(problems) == 0, "problems": problems}
