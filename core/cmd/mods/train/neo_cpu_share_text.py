# 判断: CPU 使用率は 1〜100 の整数だけを受け付ける。0 や 101 は使用率として意味がないため ValueError にし、小数や bool は型違いとして TypeError にする。


# {"責務": "CPU 使用率を日本語の一行にする", "処理": "percent の型と範囲を確認し、「CPU 使用 NN%」の形の文字列を返す", "引数": {"percent": "CPU 使用率（%）。1 以上 100 以下の int（bool は不可）"}, "戻り値": "「CPU 使用 NN%」の形の文字列", "エラー": {"TypeError": "int でない、または bool を含む", "ValueError": "1 未満または 100 を超える値"}}
def neo_cpu_share_text(percent: int) -> str:
    # 型を先に確認する（bool は int の一種だが数値として扱わない）
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent は int で指定してください")
    # 使用率の範囲を確認する
    if percent < 1 or percent > 100:
        raise ValueError("percent は 1 以上 100 以下である必要があります")
    return f"CPU 使用 {percent}%"
