# 判断: 純粋関数。副作用なし。
# 静かな時間で使える時の下限と上限（時）
_MIN_HOUR = 0
_MAX_HOUR = 23


# {"責務":"静かな時間の開始・終了が 0〜23 時の範囲か検査する","処理":"開始と終了がともに 0〜23 の整数なら ok、範囲外は problems に理由を入れる","引数":"start: 開始の時（int）、end: 終了の時（int）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"bool または int 以外は TypeError","副作用":"なし"}
def neo_chat_quiet_hours_check(start, end):
    # bool は int の部分型だが、型違いとして拒否する
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります（bool は不可）")
    # 範囲外の値ごとに理由を集める
    problems = []
    for name, value in (("開始", start), ("終了", end)):
        if not _MIN_HOUR <= value <= _MAX_HOUR:
            problems.append(f"静かな時間の{name}は {_MIN_HOUR}〜{_MAX_HOUR} 時の範囲です: {value}")
    return {"ok": not problems, "problems": problems}
