# 判断: 新しい順に keep 件を残し、残りの古い番号を昇順で返す。件数が足りていれば空のリスト。空の一覧、keep が 1 未満、型違い（bool を含む要素を含む）は例外にする。


# {"責務": "保存の古いチェックポイントのうち削除候補のステップ番号を選ぶ", "処理": "steps を昇順に並べ、新しい方から keep 件を残して、残りの古い番号を昇順のリストで返す", "引数": {"steps": "ステップ番号の一覧（int のリスト）。空でないこと", "keep": "保持件数（1 以上の int）"}, "戻り値": "削除候補のステップ番号の昇順リスト。件数が足りていれば空のリスト", "エラー": {"TypeError": "steps が list でない、要素が int でない（bool を含む）、または keep が int でない（bool を含む）", "ValueError": "steps が空、または keep が 1 未満"}}
def neo_prune_candidate_pick(steps: list, keep: int) -> list:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(steps, list):
        raise TypeError("steps は list で指定してください")
    for step in steps:
        if isinstance(step, bool) or not isinstance(step, int):
            raise TypeError("steps の要素は int で指定してください")
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep は int で指定してください")
    # 値の範囲を確認する
    if not steps:
        raise ValueError("steps は空でない必要があります")
    if keep < 1:
        raise ValueError("keep は 1 以上である必要があります")
    # 古い順に並べ、新しい keep 件を除いた残りを候補にする
    ordered = sorted(steps)
    if len(ordered) <= keep:
        return []
    return ordered[: len(ordered) - keep]
