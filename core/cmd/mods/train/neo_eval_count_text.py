# 判断: 純粋関数。副作用なし。
# {"責務":"評価の件数を「N 件」の表示文字列にする","処理":"bool を除く int かを確かめ、負なら拒否し、3 桁区切りで「N 件」にする","引数":"count: 件数（int、0 以上）","戻り値":"「N 件」の str（例: 1,234 件）","エラー":"int でない、または bool は TypeError。0 未満は ValueError"}
def neo_eval_count_text(count):
    # bool は int の部品として扱わず、型違いとして拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 件数は 0 以上のみ受け付ける
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 3 桁区切りにして「件」を付ける
    return f"{count:,} 件"
