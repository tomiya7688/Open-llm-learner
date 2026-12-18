# 判断: 割合は int 0〜100、幅は int 1〜50 に限る。埋める個数は割合×幅の整数切捨てとし、小数の丸めは行わない。bool は数値として扱わない。


# {"責務": "割合を「#」と「-」の文字列の棒にする", "処理": "percent と width の型と範囲を確認し、「#」を割合×幅/100 の整数切捨て個、残りを「-」にして返す", "引数": {"percent": "割合（int、0〜100）", "width": "棒の幅（int、1〜50）"}, "戻り値": "「#」と「-」だけからなる width 文字の str", "エラー": {"TypeError": "percent または width が int でない（bool を含む）", "ValueError": "percent が 0〜100 の外、または width が 1〜50 の外"}}
def percent_bar_text(percent: int, width: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent は int で指定してください")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    # 値の範囲を確認する
    if percent < 0 or percent > 100:
        raise ValueError("percent は 0 以上 100 以下である必要があります")
    if width < 1 or width > 50:
        raise ValueError("width は 1 以上 50 以下である必要があります")
    # 埋める個数は整数の割り算（切捨て）で求める
    filled = percent * width // 100
    return "#" * filled + "-" * (width - filled)
