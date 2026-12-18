# 判断: 長文の境界は 1000 文字以上を「長文」とする。bool は整数として扱わず TypeError、負の値は ValueError とする。


# {"責務": "メッセージの文字数を日本語の一行にする", "処理": "length を「N 文字」の形にし、1000 以上なら「（長文）」を付ける", "引数": {"length": "メッセージの文字数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "length が int でない（bool を含む）", "ValueError": "length が負"}}
def neo_message_length_text(length: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    # 範囲を確認する
    if length < 0:
        raise ValueError("length は 0 以上である必要があります")
    # 1000 文字以上は長文として印を付ける
    if length >= 1000:
        return f"{length} 文字（長文）"
    return f"{length} 文字"
