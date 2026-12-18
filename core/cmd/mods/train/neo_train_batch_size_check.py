# 判断: 純粋関数。副作用なし。


# {"責務": "バッチの大きさ（int）が 1 以上 4096 以下かを検査し、結果と問題の一覧を返す", "処理": "引数の型（bool を除く int）を確認し、範囲外なら問題の一覧に説明を入れる", "引数": {"batch_size": "バッチの大きさの int"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。範囲内なら ok が true で problems は空", "エラー": {"TypeError": "batch_size が int でない（bool を含む）"}}
def neo_train_batch_size_check(batch_size: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(batch_size, bool) or not isinstance(batch_size, int):
        raise TypeError("batch_size は int で指定してください")
    problems = []
    # 範囲外なら問題の一覧に入れる
    if batch_size < 1 or batch_size > 4096:
        problems.append(f"バッチの大きさは 1 以上 4096 以下である必要があります: {batch_size}")
    return {"ok": not problems, "problems": problems}
