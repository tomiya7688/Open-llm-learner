# 判断: 純粋関数。副作用なし。


# {"責務": "勾配の積み上げ回数（int）が 1 以上 1024 以下かを検査し、結果と問題の一覧を返す", "処理": "引数の型（bool を除く int）を確認し、範囲外なら問題の一覧に説明を入れる", "引数": {"accum_steps": "勾配の積み上げ回数の int"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。範囲内なら ok が true で problems は空", "エラー": {"TypeError": "accum_steps が int でない（bool を含む）"}}
def neo_train_grad_accum_check(accum_steps: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(accum_steps, bool) or not isinstance(accum_steps, int):
        raise TypeError("accum_steps は int で指定してください")
    problems = []
    # 範囲外なら問題の一覧に入れる
    if accum_steps < 1 or accum_steps > 1024:
        problems.append(f"勾配の積み上げ回数は 1 以上 1024 以下である必要があります: {accum_steps}")
    return {"ok": not problems, "problems": problems}
