# 判断: 使用率は整数切捨てにし、100 を超えたら 100 で止める。bool は int として扱わず TypeError とする。


# {"責務": "文脈の使用率を「文脈 NN%」の日本語の表示にする", "処理": "100×使用量÷最大量を整数切捨てし、100 を上限にして「文脈 NN%」の形にする", "引数": {"used": "使用量。0 以上の int（bool 不可）", "maximum": "最大量。1 以上の int（bool 不可）"}, "戻り値": "「文脈 NN%」形式の str", "エラー": {"TypeError": "used か maximum が int でない（bool を含む）", "ValueError": "used が負、または maximum が 1 未満"}}
def neo_context_used_percent(used: int, maximum: int) -> str:
    # 型を先に確認する（bool は int と同じ扱いにしない）
    if isinstance(used, bool) or not isinstance(used, int):
        raise TypeError("used は int で指定してください")
    if isinstance(maximum, bool) or not isinstance(maximum, int):
        raise TypeError("maximum は int で指定してください")
    # 値の範囲を確認する
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if maximum < 1:
        raise ValueError("maximum は 1 以上である必要があります")
    # 整数切捨てで割合を出し、100 を上限にする
    percent = min(100, 100 * used // maximum)
    return f"文脈 {percent}%"
