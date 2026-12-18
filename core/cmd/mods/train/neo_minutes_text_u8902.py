# 判断: 純粋関数。副作用なし。


# {"責務": "分数を読みやすい日本語の時間表示にする", "処理": "minutes が 60 未満なら「N 分」、60 以上なら「H 時間 M 分」の文字列にする", "引数": {"minutes": "分。0 以上の int（bool は不可）"}, "戻り値": "「N 分」または「H 時間 M 分」形式の文字列", "エラー": {"TypeError": "minutes が int でない、または bool", "ValueError": "minutes が負"}}
def neo_minutes_text_u8902(minutes: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError("minutes は int で指定してください")
    # 範囲を確認する
    if minutes < 0:
        raise ValueError("minutes は 0 以上である必要があります")
    # 60 分未満はそのまま分で表示する
    if minutes < 60:
        return f"{minutes} 分"
    # 60 分以上は時間と分に分けて表示する
    hours, rest = divmod(minutes, 60)
    return f"{hours} 時間 {rest} 分"
