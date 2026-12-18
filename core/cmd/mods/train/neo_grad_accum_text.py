# 判断: 純粋関数。副作用なし。


# {"責務": "勾配の累積回数と実効バッチから、実効バッチの表示を作る", "処理": "accum_steps と batch_size の積を求め、「実効バッチ N」の形の一行にする", "引数": {"accum_steps": "勾配の累積回数。1 以上の int", "batch_size": "実効バッチ（1 回あたりの幅）。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "どちらかが 1 未満"}}
def grad_accum_text(accum_steps: int, batch_size: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(accum_steps, bool) or not isinstance(accum_steps, int):
        raise TypeError("accum_steps は int で指定してください")
    if isinstance(batch_size, bool) or not isinstance(batch_size, int):
        raise TypeError("batch_size は int で指定してください")
    # 値の範囲を確認する
    if accum_steps < 1:
        raise ValueError("accum_steps は 1 以上である必要があります")
    if batch_size < 1:
        raise ValueError("batch_size は 1 以上である必要があります")
    # 実効バッチは累積回数と幅の積
    return f"実効バッチ {accum_steps * batch_size}"
