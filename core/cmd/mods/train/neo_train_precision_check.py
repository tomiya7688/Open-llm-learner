# 判断: 純粋関数。副作用なし。
# 計算の精度（str）が fp32・fp16・bf16 のいずれかかを確かめ、他は problems に入れて返す（U9410）。
_VALID = ("fp32", "fp16", "bf16")


# {"責務":"計算の精度が使える値かを確かめる","処理":"precision が str かを確かめ、fp32・fp16・bf16 のいずれかなら ok、他なら問題を一件 problems に入れる","引数":{"precision":"計算の精度。str"},"戻り値":{"ok":"問題がなければ true","problems":"見つかった問題の文字列のリスト（問題がなければ空）"},"エラー":{"TypeError":"precision が str でない"}}
def neo_train_precision_check(precision: str) -> dict:
    # 型を先に確かめる
    if not isinstance(precision, str):
        raise TypeError("precision は str で指定してください")
    problems = []
    # 対応しない値は例外にせず問題として集める
    if precision not in _VALID:
        problems.append("precision は fp32・fp16・bf16 のいずれかで指定してください")
    return {"ok": not problems, "problems": problems}
