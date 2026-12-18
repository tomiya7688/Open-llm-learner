# 判断: 純粋関数。副作用なし。
# 静かな時間で使える時の下限と上限（時）
_MIN_HOUR = 0
_MAX_HOUR = 23


# {"責務":"静かな時間の開始・終了を「HH時〜HH時」の表示文字列にする","処理":"開始と終了を 2 桁に揃えて「時〜時」の形にする。範囲外は拒否する","引数":"start: 開始の時（int、0〜23）、end: 終了の時（int、0〜23）","戻り値":"表示文字列（str）","エラー":"bool または int 以外は TypeError、範囲外は ValueError","副作用":"なし"}
def neo_chat_quiet_hours_text(start, end):
    # bool は int の部分型だが、型違いとして拒否する
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります（bool は不可）")
    # 表示できない時は拒否する
    for name, value in (("開始", start), ("終了", end)):
        if not _MIN_HOUR <= value <= _MAX_HOUR:
            raise ValueError(f"静かな時間の{name}は {_MIN_HOUR}〜{_MAX_HOUR} 時の範囲です: {value}")
    return f"{start:02d}時〜{end:02d}時"
