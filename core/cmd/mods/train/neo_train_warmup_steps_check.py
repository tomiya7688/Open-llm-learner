# 判断: 純粋関数。副作用なし。
# {"責務": "ウォームアップの手数が学習の総手数より少ないかを確認する", "処理": "両引数の型（bool を除く int）と範囲を確認し、warmup_steps が total_steps 未満なら ok、以上なら problems に理由を入れて返す", "引数": {"warmup_steps": "ウォームアップの手数。0 以上の int", "total_steps": "学習の総手数。1 以上の int"}, "戻り値": {"ok": "総手数未満なら true、以上なら false", "problems": "見つかった問題の文字列の配列。問題がなければ空配列"}, "エラー": {"TypeError": "どちらかの引数が int でない（bool を含む）", "ValueError": "warmup_steps が負、または total_steps が 1 未満"}}
def neo_train_warmup_steps_check(warmup_steps: int, total_steps: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(warmup_steps, bool) or not isinstance(warmup_steps, int):
        raise TypeError("warmup_steps は int で指定してください")
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise TypeError("total_steps は int で指定してください")
    # 範囲外の値は入力の誤りとして拒否する
    if warmup_steps < 0:
        raise ValueError("warmup_steps は 0 以上である必要があります")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")
    # ウォームアップが総手数より短いときだけ問題なし
    if warmup_steps < total_steps:
        return {"ok": True, "problems": []}
    return {
        "ok": False,
        "problems": [f"ウォームアップの手数 {warmup_steps} が学習の総手数 {total_steps} 以上です"],
    }
