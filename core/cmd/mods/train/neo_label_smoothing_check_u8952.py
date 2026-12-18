# 判断: 純粋関数。副作用なし。
# {"責務": "ラベル平滑化の値が 0.0 以上 0.3 以下かを判定する", "処理": "値の型を確認し、0.0 以上 0.3 以下なら ok、外れたら problems に「平滑化が範囲外」を入れる", "引数": {"smoothing": "ラベル平滑化（float）。int も可、bool は不可"}, "戻り値": "ok（bool）と problems（list）を持つ辞書", "エラー": {"TypeError": "smoothing が数値でない、または bool"}, "補足": "範囲外は ValueError にせず problems で返す"}
def label_smoothing_check(smoothing: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(smoothing, bool) or not isinstance(smoothing, (int, float)):
        raise TypeError("smoothing は数値で指定してください")
    # 0.0 以上 0.3 以下なら範囲内
    problems = []
    if not (0.0 <= smoothing <= 0.3):
        problems.append("平滑化が範囲外")
    return {"ok": len(problems) == 0, "problems": problems}
