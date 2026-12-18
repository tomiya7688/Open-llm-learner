# 判断: 純粋関数。副作用なし。
# {"責務": "勾配の積み上げ回数を「N 回分を積み上げ」の一行にする", "処理": "int 型（bool を除く）と 1 以上の範囲を確認し、表示用の文字列を作る", "引数": {"steps": "勾配を積み上げる回数。1 以上の int（bool は不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "steps が int でない（bool を含む）", "ValueError": "steps が 1 未満"}}
def neo_train_grad_accum_text(steps: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は int で指定してください")
    # 積み上げ回数は 1 以上である必要がある
    if steps < 1:
        raise ValueError("steps は 1 以上である必要があります")
    return f"{steps} 回分を積み上げ"
