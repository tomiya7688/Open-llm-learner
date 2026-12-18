# 判断: 差は保存ステップの単純な引き算で求める。現在が前回より小さい場合は順序が逆なので ValueError とする。
# {"責務": "前回と現在の保存ステップの差を「N ステップ前に保存」の一行にする", "処理": "両引数の型と範囲を確認し、現在のステップから前回のステップを引いた差を表示用の文字列にする", "引数": {"prev_step": "前回の保存ステップ。0 以上の int", "cur_step": "現在のステップ。prev_step 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "どちらかが int でない、または bool である", "ValueError": "どちらかが負、または cur_step が prev_step より小さい"}}
def neo_ckpt_gap_text(prev_step: int, cur_step: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(prev_step, bool) or not isinstance(prev_step, int):
        raise TypeError("prev_step は int で指定してください")
    if isinstance(cur_step, bool) or not isinstance(cur_step, int):
        raise TypeError("cur_step は int で指定してください")
    # 値の範囲を確認する
    if prev_step < 0 or cur_step < 0:
        raise ValueError("ステップは 0 以上である必要があります")
    if cur_step < prev_step:
        raise ValueError("cur_step は prev_step 以上である必要があります")
    # 現在から前回を引いた差を表示する
    gap = cur_step - prev_step
    return f"{gap} ステップ前に保存"
