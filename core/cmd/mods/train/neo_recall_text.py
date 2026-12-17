# 判断: 再現率は 0〜1 の範囲だけを受け付ける。NaN は範囲外比較で弾かれるため ValueError になる。bool は数値扱いせず TypeError とする。
# {"責務": "再現率を小数第3位の日本語の一行にする", "処理": "0 以上 1 以下の数を検査し、小数第3位に整形して「再現率 0.800」の形で返す", "引数": {"recall": "再現率。0 以上 1 以下の int または float"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "recall が数値でない、または bool である", "ValueError": "recall が 0 未満、1 より大きい、または NaN"}, "補足": "整形は組み込みの書式指定を使い、四捨五入の規則は書式に従う"}
def recall_text(recall: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(recall, bool) or not isinstance(recall, (int, float)):
        raise TypeError("recall は数値で指定してください")
    # 範囲外と NaN を同じ条件で弾く
    if not (0.0 <= recall <= 1.0):
        raise ValueError("recall は 0 以上 1 以下である必要があります")
    return f"再現率 {recall:.3f}"
