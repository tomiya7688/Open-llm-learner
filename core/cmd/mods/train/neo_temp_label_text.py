# 判断: 温度は 0 以上 2 以下を受け付ける。区切りは 0（決定的）、0 より大きく 0.7 未満（慎重）、0.7 以上 1.2 未満（標準）、1.2 以上（自由）とする。NaN と無限大は範囲外として ValueError にする。bool は数値として扱わず TypeError とする。


# {"責務": {"temp_label_text": "温度を「温度 0.70（慎重）」の形の表示文字列にする"}, "処理": ["temp の型を確かめる（bool を含む）", "temp が 0 以上 2 以下の有限な数か確かめる", "0, 0 より大きく 0.7 未満, 0.7 以上 1.2 未満, 1.2 以上の区分で呼び名を決める", "小数第2位の温度と呼び名を「温度 X.XX（呼び名）」の形にする"], "引数": {"temp": "温度。0 以上 2 以下の int または float（bool 不可）"}, "戻り値": {"文字列": "「温度 0.70（慎重）」の形の表示文字列"}, "エラー": {"TypeError": "temp が int または float でない（bool を含む）", "ValueError": "temp が 0 未満、2 より大きい、または NaN や無限大"}}
def temp_label_text(temp: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(temp, bool) or not isinstance(temp, (int, float)):
        raise TypeError("temp は数値で指定してください")
    # 範囲外と NaN を一度に弾く（NaN は比較が偽になるため否定で判定する）
    if not (0 <= temp <= 2):
        raise ValueError("temp は 0 以上 2 以下である必要があります")
    # 区分ごとに呼び名を決める
    if temp == 0:
        label = "決定的"
    elif temp < 0.7:
        label = "慎重"
    elif temp < 1.2:
        label = "標準"
    else:
        label = "自由"
    return f"温度 {temp:.2f}（{label}）"
