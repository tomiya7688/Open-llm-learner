# 判断: 純粋関数。副作用なし。
# {"責務":"困惑度を「困惑度 N.N」の表示文字列にする","処理":"float かを確かめ、0 以下は拒否し、小数 1 桁で「困惑度 N.N」にする","引数":"ppl: 困惑度（float、0 より大きい）","戻り値":"「困惑度 N.N」の str","エラー":"float でない時は TypeError。0 以下は ValueError"}
def neo_eval_ppl_text(ppl):
    # bool や int は困惑度として扱わず、型違いとして拒否する
    if isinstance(ppl, bool) or not isinstance(ppl, float):
        raise TypeError("ppl は float で指定してください")
    # 困惑度は 0 より大きい値のみ受け付ける
    if ppl <= 0:
        raise ValueError("ppl は 0 より大きい値で指定してください")
    # 小数 1 桁の表示にする
    return f"困惑度 {ppl:.1f}"
