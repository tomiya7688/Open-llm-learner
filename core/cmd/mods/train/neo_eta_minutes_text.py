# 判断: 60 分未満は「約N分」、60 分以上は約を付けず「N時間M分」とし、分が 0 の時は「N時間」とする。負は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "残り分数を人が読みやすい時間の文字列にする", "処理": "60 分未満は「約N分」にする。60 分以上は時間と分に分け、分が 0 なら「N時間」、そうでなければ「N時間M分」にする", "引数": {"minutes": "残り分数（int）。0 以上"}, "戻り値": "例 約12分、1時間5分、2時間 の形の文字列", "エラー": {"TypeError": "minutes が int でない（bool を含む）", "ValueError": "minutes が負"}}
def eta_minutes_text(minutes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError("minutes は int で指定してください")
    if minutes < 0:
        raise ValueError("minutes は 0 以上である必要があります")
    # 60 分未満はそのまま分で表す
    if minutes < 60:
        return f"約{minutes}分"
    # 60 分以上は時間と分に分ける
    hours, rest = divmod(minutes, 60)
    if rest == 0:
        return f"{hours}時間"
    return f"{hours}時間{rest}分"
