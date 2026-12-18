# 判断: 純粋関数。副作用なし。
# 最良との差を「最良から N.N 点差」の文字列にする。負の差は範囲外として拒否する。


# {"責務":"最良との差を表示用の文字列にする","処理":"差が 0 以上なら小数第 1 位までの「最良から N.N 点差」を返す。負の値は拒否する","引数":{"gap":"最良との差。float（int も可、bool は不可）"},"戻り値":"「最良から N.N 点差」の str","エラー":{"TypeError":"gap が数値でない（bool を含む）","ValueError":"gap が負の値"}}
def neo_eval_gap_text(gap: float) -> str:
    # 型を先に確認する（bool は int の一種なので拒否する）
    if isinstance(gap, bool) or not isinstance(gap, (int, float)):
        raise TypeError("gap は float で指定してください")
    # 差が負なら範囲外として拒否する
    if gap < 0:
        raise ValueError("gap は 0 以上で指定してください")
    return f"最良から {gap:.1f} 点差"
