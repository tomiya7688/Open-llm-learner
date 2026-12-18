# 判断: 純粋関数。副作用なし。
# {"責務": "ウォームアップの手数を表示用の一行にする", "処理": "int 型（bool を除く）と 0 以上の範囲を確認し、0 なら「ウォームアップなし」、1 以上なら「ウォームアップ N 手」の文字列を返す", "引数": {"warmup_steps": "ウォームアップの手数。0 以上の int（bool は不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "warmup_steps が int でない（bool を含む）", "ValueError": "warmup_steps が負"}}
def neo_train_warmup_steps_text(warmup_steps: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(warmup_steps, bool) or not isinstance(warmup_steps, int):
        raise TypeError("warmup_steps は int で指定してください")
    # 手数は 0 以上である必要がある
    if warmup_steps < 0:
        raise ValueError("warmup_steps は 0 以上である必要があります")
    # 0 手のときはウォームアップを行わない表示にする
    if warmup_steps == 0:
        return "ウォームアップなし"
    return f"ウォームアップ {warmup_steps} 手"
