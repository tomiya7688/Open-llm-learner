# 判断: 純粋関数。副作用なし。
# 評価の点数（0〜1）を「NN.N 点」の文にする（U9041）。外部への通信・保存は行わない。

# {"責務":"評価の点数（float 0〜1）を百分率の「NN.N 点」の文にする","処理":"型と範囲を確かめ、100 倍して小数 1 桁の文にする","引数":"score: float 0〜1","戻り値":"str（例: 85.0 点）","エラー":"型が違う時は TypeError、範囲外や非数は ValueError"}
def neo_eval_score_text(score):
    # float 以外（int・bool を含む）は推測せずに拒否する
    if not isinstance(score, float):
        raise TypeError("score は float で指定してください")
    # NaN は比較が偽になるため、範囲外として拒否される
    if not (0.0 <= score <= 1.0):
        raise ValueError("score は 0〜1 の範囲で指定してください")
    return f"{score * 100:.1f} 点"
