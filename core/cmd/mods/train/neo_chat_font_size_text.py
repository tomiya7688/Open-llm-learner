# 判断: 純粋関数。副作用なし。
# 文字の大きさの下限と上限（点）
_MIN_PT = 10
_MAX_PT = 28


# {"責務":"文字の大きさを表示用の文字列にする","処理":"10〜28 の整数を「文字 N 点」の形式に変える","引数":"value: 文字の大きさ（int、10〜28）","戻り値":"表示文字列（str）","エラー":"bool または int 以外は TypeError、範囲外は ValueError","副作用":"なし"}
def neo_chat_font_size_text(value):
    # bool は int の部分型だが、型違いとして拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は int である必要があります（bool は不可）")
    # 範囲外は表示できないので拒否
    if not _MIN_PT <= value <= _MAX_PT:
        raise ValueError(f"文字の大きさは {_MIN_PT}〜{_MAX_PT} の範囲です: {value}")
    return f"文字 {value} 点"
