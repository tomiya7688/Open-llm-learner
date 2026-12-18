# 判断: 保持件数は int の 1 以上、保存数は int の 0 以上のみ受け付ける。保存数が保持件数を超えた分を消す数として返し、超えていなければ 0 とする。bool は数値として扱わず TypeError、範囲外は ValueError とする。


# {"責務": "保持件数を超えたチェックポイントのうち、古いものを消す件数を求める", "処理": "saved から keep を引いた値を返し、0 以下なら 0 を返す", "引数": {"keep": "保持する件数。1 以上の int", "saved": "保存済みの件数。0 以上の int"}, "戻り値": "消す件数（0 以上の int）", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "keep が 1 未満、または saved が負"}}
def neo_checkpoint_keep_check(keep: int, saved: int) -> int:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep は int で指定してください")
    if isinstance(saved, bool) or not isinstance(saved, int):
        raise TypeError("saved は int で指定してください")
    # 範囲を確認する
    if keep < 1:
        raise ValueError("keep は 1 以上である必要があります")
    if saved < 0:
        raise ValueError("saved は 0 以上である必要があります")
    # 保持件数を超えた分だけ消す（超えていなければ 0）
    return max(0, saved - keep)
