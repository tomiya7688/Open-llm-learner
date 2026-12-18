# 判断: 保存判定は step が every の正の倍数で、かつ 0 より大きい時だけ True にする。step=0 は保存対象にしない。


# {"責務": "チェックポイントを保存すべきステップかを判定する", "処理": "step が 0 より大きく、かつ every の倍数かを確認する", "引数": {"step": "現在のステップ番号。0 以上の int", "every": "保存間隔。1 以上の int"}, "戻り値": "保存すべきなら True、そうでなければ False", "エラー": {"TypeError": "step または every が int でない（bool を含む）", "ValueError": "step が負、または every が 1 未満"}}
def neo_save_due_check(step: int, every: int) -> bool:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int で指定してください")
    # 値の範囲を確認する
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    if every < 1:
        raise ValueError("every は 1 以上である必要があります")
    # 0 より大きく every の倍数の時だけ保存する
    return step > 0 and step % every == 0
