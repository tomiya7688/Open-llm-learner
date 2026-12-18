# 判断: 純粋関数。副作用なし。
"""評価の点数（float）を「N.N 点」形式の表示文字列にする。"""


# {"責務":"評価の点数を表示文字列にする","処理":"点数の型と範囲を検証し「N.N 点」の文字列を作る","引数":"score: float 点数（0.0 以上 100.0 以下）","戻り値":"str 「N.N 点」形式の文字列","エラー":"float 以外（int と bool を含む）は TypeError、範囲外（NaN を含む）は ValueError"}
def neo_eval_score_text_u9374(score):
    # int と bool は float ではないので、先に拒否する
    if isinstance(score, bool) or not isinstance(score, float):
        raise TypeError("点数は float で指定してください")
    # NaN は比較が偽になるため、範囲の条件を肯定形で書いて弾く
    if not (0.0 <= score <= 100.0):
        raise ValueError("点数は 0.0 以上 100.0 以下で指定してください")
    return f"{score:.1f} 点"
