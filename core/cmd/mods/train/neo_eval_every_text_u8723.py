# 判断: 評価の間隔は 1 以上の int ステップとし、「N ステップごとに評価」の形で返す。bool は int として扱わない。


# {"責務": "評価の間隔を日本語の一行にする", "処理": "間隔が 1 以上の int であることを確かめ、「N ステップごとに評価」の文字列を組み立てる", "引数": {"every": "評価の間隔（ステップ）。1 以上の int"}, "戻り値": "例「100 ステップごとに評価」の文字列", "エラー": {"TypeError": "every が int でない（bool を含む）", "ValueError": "every が 1 未満"}}
def neo_eval_every_text_u8723(every: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int で指定してください")
    # 値の範囲を確認する
    if every < 1:
        raise ValueError("every は 1 以上である必要があります")
    return f"{every} ステップごとに評価"
