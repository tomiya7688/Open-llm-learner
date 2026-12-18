# 判断: 純粋関数。副作用なし。


# {"責務": "学習の周回（int）が 0 以上 10000 以下かを検査し、結果と問題の一覧を返す", "処理": "引数の型（bool を除く int）を確認し、範囲外なら問題の一覧に説明を入れる", "引数": {"epoch": "学習の周回の int"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。範囲内なら ok が true で problems は空", "エラー": {"TypeError": "epoch が int でない（bool を含む）"}}
def neo_train_epoch_check(epoch: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(epoch, bool) or not isinstance(epoch, int):
        raise TypeError("epoch は int で指定してください")
    problems = []
    # 範囲外なら問題の一覧に入れる
    if epoch < 0 or epoch > 10000:
        problems.append(f"周回は 0 以上 10000 以下である必要があります: {epoch}")
    return {"ok": not problems, "problems": problems}
