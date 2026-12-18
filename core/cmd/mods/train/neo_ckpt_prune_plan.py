# 判断: 新しい順に keep 件を残し、残りを削除対象とする。keep は 1 以上の整数、ステップ番号は int のみとし、bool は整数として扱わない。空の一覧は削除対象なしとして空の list を返す。


# {"責務": "チェックポイントの削除対象を決める", "処理": "steps を新しい順（降順）に並べ、先頭の keep 件を残す。残り（古いもの）を昇順の list にして返す", "引数": {"steps": "ステップ番号の list[int]。空でもよい", "keep": "残す件数。1 以上の int"}, "戻り値": "削除対象のステップ番号を昇順にした list[int]。削除対象がなければ空の list", "エラー": {"TypeError": "steps が list でない、要素が int でない（bool を含む）、または keep が int でない（bool を含む）", "ValueError": "keep が 1 未満"}}
def neo_ckpt_prune_plan(steps: list[int], keep: int) -> list[int]:
    # 型を先に確認する
    if not isinstance(steps, list):
        raise TypeError("steps は list で指定してください")
    for step in steps:
        # 各要素は bool を除く int であること
        if isinstance(step, bool) or not isinstance(step, int):
            raise TypeError("steps の要素は int で指定してください")
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep は int で指定してください")
    # 残す件数は 1 件以上
    if keep < 1:
        raise ValueError("keep は 1 以上である必要があります")
    # 新しい順に並べ、先頭 keep 件より後ろ（古いもの）を削除対象にする
    newest_first = sorted(steps, reverse=True)
    targets = newest_first[keep:]
    # 削除対象は昇順で返す
    return sorted(targets)
