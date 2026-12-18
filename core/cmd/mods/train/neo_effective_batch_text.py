# 判断: 範囲外（1 未満）は ValueError、型違い（bool を含む）は TypeError とする。実効バッチは マイクロバッチ × 累積数 の積で表す。
# {"責務": "実効バッチの大きさを日本語の一行にする", "処理": "micro と accum の積を求め、「実効バッチ N」の形で返す", "引数": {"micro": "マイクロバッチ数。1 以上の int", "accum": "勾配累積数。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "引数が 1 未満"}}
def neo_effective_batch_text(micro: int, accum: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("micro", micro), ("accum", accum)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 値の範囲を確認する
    for name, value in (("micro", micro), ("accum", accum)):
        if value < 1:
            raise ValueError(f"{name} は 1 以上である必要があります")
    # 積を実効バッチとして表示する
    return f"実効バッチ {micro * accum}"
