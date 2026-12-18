# 判断: 乱数の種は負の値も含めてそのまま表示する。型違い（bool を含む）は TypeError とする。


# {"責務": "乱数の種を日本語の一行にする", "処理": "seed が int であることを確かめ、「種 N」の形に整形する", "引数": {"seed": "乱数の種。int（bool は不可）"}, "戻り値": "「種 N」の形の文字列", "エラー": {"TypeError": "seed が int でない、または bool"}}
def neo_seed_label_text(seed: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 値の範囲は制限しないため、そのまま整形する
    return f"種 {seed}"
