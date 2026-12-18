# 判断: 純粋関数。副作用なし。


# {"責務": "学習の周回（int 0 以上）を表示用の「周回 N」の一行にする", "処理": "引数の型（bool を除く int）と 0 以上を確認し、「周回 N」の文字列を作る", "引数": {"epoch": "学習の周回。0 以上の int"}, "戻り値": "「周回 N」の一行文字列", "エラー": {"TypeError": "epoch が int でない（bool を含む）", "ValueError": "epoch が負"}}
def neo_train_epoch_text(epoch: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(epoch, bool) or not isinstance(epoch, int):
        raise TypeError("epoch は int で指定してください")
    # 仕様の範囲（0 以上）を確認する
    if epoch < 0:
        raise ValueError("epoch は 0 以上である必要があります")
    return f"周回 {epoch}"
