# 判断: 評価間隔は 1 以上の int のみ受け付ける。範囲外は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "評価間隔を日本語の一行にする", "処理": "every が int かつ 1 以上であることを確かめ、「N ステップごとに評価」の形に整形する", "引数": {"every": "評価間隔（ステップ数）。1 以上の int（bool は不可）"}, "戻り値": "「N ステップごとに評価」の形の文字列", "エラー": {"TypeError": "every が int でない、または bool", "ValueError": "every が 1 未満"}}
def neo_eval_every_text_u8514(every: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int で指定してください")
    # 範囲を確認する（0 以下は評価間隔として意味を持たない）
    if every < 1:
        raise ValueError("every は 1 以上である必要があります")
    return f"{every} ステップごとに評価"
