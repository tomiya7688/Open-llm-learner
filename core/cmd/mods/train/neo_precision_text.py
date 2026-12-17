# 判断: 適合率は 0 以上 1 以下の数に限る。NaN は比較が偽になるため範囲外として ValueError にする。表示は Python の標準の小数第3位の丸めに従う。
# {"責務": "適合率を小数第3位の表示文字列にする", "処理": "value が数値（bool は不可）で 0 以上 1 以下か確認し、「適合率 0.875」の形で返す", "引数": {"value": "適合率。0 以上 1 以下の int か float（bool は不可）"}, "戻り値": "表示用の一行 str", "エラー": {"TypeError": "value が int か float でない、または bool", "ValueError": "value が 0 以上 1 以下の範囲外（NaN を含む）"}}
def neo_precision_text(value: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")
    # 0 以上 1 以下の範囲か確認する（NaN もここで弾く）
    if not (0.0 <= value <= 1.0):
        raise ValueError("value は 0 以上 1 以下である必要があります")
    return f"適合率 {float(value):.3f}"
