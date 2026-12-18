# 判断: alpha÷ランクは誤差を避けるため Decimal で計算し、小数 2 桁の四捨五入は .5 を切り上げる。alpha とランクは 1 以上の int に限り、範囲外は ValueError、型違い（bool を含む）は TypeError にする。


import decimal


# {"責務": "alpha とランクから LoRA のスケールを小数 2 桁の表示文字列にする", "処理": "alpha とランクの型と範囲を確認し、alpha÷ランクを Decimal で求めて小数 2 桁に四捨五入し「スケール N.NN」の形で返す", "引数": {"alpha": "LoRA の alpha。1 以上の int", "rank": "LoRA のランク。1 以上の int"}, "戻り値": "表示用の一行文字列（例: スケール 2.00）", "エラー": {"TypeError": "alpha または rank が int でない（bool を含む）", "ValueError": "alpha または rank が 1 未満"}}
def neo_lora_scale_text(alpha: int, rank: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(alpha, bool) or not isinstance(alpha, int):
        raise TypeError("alpha は int で指定してください")
    if isinstance(rank, bool) or not isinstance(rank, int):
        raise TypeError("rank は int で指定してください")
    # 値の範囲を確認する（0 で割らないよう、ランクは 1 以上に限る）
    if alpha < 1:
        raise ValueError("alpha は 1 以上である必要があります")
    if rank < 1:
        raise ValueError("rank は 1 以上である必要があります")
    # 二進の誤差を避けるため Decimal で割り、.5 は切り上げて小数 2 桁にする
    scale = decimal.Decimal(alpha) / decimal.Decimal(rank)
    text = scale.quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP)
    return f"スケール {text}"
