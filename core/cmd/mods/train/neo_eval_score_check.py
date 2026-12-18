# 判断: 純粋関数。副作用なし。
"""評価の点数（float）が 0.0 以上 100.0 以下か検査する。"""


# {"責務":"評価の点数の範囲を検査する","処理":"点数の型を確かめ、0.0 以上 100.0 以下なら ok、外れていれば problems に説明を入れて返す","引数":"score: float 検査する点数","戻り値":"dict ok（bool）と problems（str の list）を持つ辞書","エラー":"float 以外（int と bool を含む）は TypeError。範囲外（NaN を含む）は ValueError ではなく problems に入れる"}
def neo_eval_score_check(score):
    # int と bool は float ではないので、先に拒否する
    if isinstance(score, bool) or not isinstance(score, float):
        raise TypeError("点数は float で指定してください")
    problems = []
    # NaN は比較が偽になるため、範囲の条件を肯定形で書いて判定する
    if not (0.0 <= score <= 100.0):
        problems.append(f"点数が範囲外です（0.0 以上 100.0 以下）: {score}")
    return {"ok": not problems, "problems": problems}
