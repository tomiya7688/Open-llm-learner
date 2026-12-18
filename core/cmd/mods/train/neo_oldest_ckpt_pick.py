# 判断: ステップ番号は int だけを受け付け、bool は整数として扱わない。空の一覧は最古を決められないため ValueError とする。


# {"責務": "チェックポイントのステップ番号一覧から最も古いもの（最小値）を選ぶ", "処理": "steps が list で各要素が int であることを確認し、空でなければ最小値を返す", "引数": {"steps": "ステップ番号の list[int]。空でないこと"}, "戻り値": "最小のステップ番号（int）", "エラー": {"TypeError": "steps が list でない、または要素が int でない（bool を含む）", "ValueError": "steps が空"}}
def neo_oldest_ckpt_pick(steps: list[int]) -> int:
    # 型を先に確認する
    if not isinstance(steps, list):
        raise TypeError("steps は list で指定してください")
    for step in steps:
        # 各要素は bool を除く int であること
        if isinstance(step, bool) or not isinstance(step, int):
            raise TypeError("steps の要素は int で指定してください")
    # 空の一覧からは最古を決められない
    if not steps:
        raise ValueError("steps は空にできません")
    return min(steps)
