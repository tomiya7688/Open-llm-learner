# 判断: F1 は 0〜1 の範囲だけを受け付ける。NaN は範囲外比較で弾かれるため ValueError になる。bool は数値扱いせず TypeError とする。
# {"責務": "F1 スコアを小数第3位の日本語の一行にする", "処理": "0 以上 1 以下の数を検査し、小数第3位に整形して「F1 0.833」の形で返す", "引数": {"f1": "F1 スコア。0 以上 1 以下の int または float"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "f1 が数値でない、または bool である", "ValueError": "f1 が 0 未満、1 より大きい、または NaN"}, "補足": "整形は組み込みの書式指定を使い、四捨五入の規則は書式に従う"}
def f1_text(f1: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(f1, bool) or not isinstance(f1, (int, float)):
        raise TypeError("f1 は数値で指定してください")
    # 範囲外と NaN を同じ条件で弾く
    if not (0.0 <= f1 <= 1.0):
        raise ValueError("f1 は 0 以上 1 以下である必要があります")
    return f"F1 {f1:.3f}"
