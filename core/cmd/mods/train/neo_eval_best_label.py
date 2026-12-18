# 判断: 純粋関数。副作用なし。
# 最良の印（bool）を「最良」「他」の表示ラベルにする。bool 以外は受け付けない。


# {"責務":"評価結果の最良の印を表示ラベルにする","処理":"True なら「最良」、False なら「他」を返す。bool 以外は型違いとして拒否する","引数":{"is_best":"最良かどうかの印。bool"},"戻り値":"「最良」または「他」の str","エラー":{"TypeError":"is_best が bool でない（int を含む）"}}
def neo_eval_best_label(is_best: bool) -> str:
    # 型を先に確認する（bool は int の一種なので、bool 以外は全て拒否する）
    if not isinstance(is_best, bool):
        raise TypeError("is_best は bool で指定してください")
    # 印に応じたラベルを返す
    return "最良" if is_best else "他"
