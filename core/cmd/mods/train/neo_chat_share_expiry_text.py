# 判断: 純粋関数。副作用なし。
_最小日数 = 1
_最大日数 = 30


# {"責務":"共有の期限日数を利用者向けの文言にする","処理":"1〜30 の整数であることを確かめ、「N 日後まで」の文字列を作る","引数":"days 期限（int、日）","戻り値":"「N 日後まで」の文字列（str）","エラー":"int 以外（bool を含む）は TypeError、1〜30 の範囲外は ValueError"}
def neo_chat_share_expiry_text(days):
    # bool は int の下位型だが、数値として扱わず拒否する
    if type(days) is not int:
        raise TypeError("days は int である必要があります")
    if not (_最小日数 <= days <= _最大日数):
        raise ValueError("days は 1 以上 30 以下である必要があります")
    return f"{days} 日後まで"
