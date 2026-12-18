# 判断: 1 時間以上は「N 時間 M 分」、1 時間未満は「M 分」にする。負の分と bool・非 int は拒否する。
# 入力の分は整数のみとし、小数の丸めは行わない。


# {"責務": "セッション開始からの経過分を表示用の日本語にする", "処理": "分を 60 で割って時間と分に分け、時間が 0 なら「M 分」、1 以上なら「N 時間 M 分」を返す", "引数": {"minutes": "経過分。0 以上の int"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "minutes が int でない（bool を含む）", "ValueError": "minutes が負"}}
def neo_session_age_text(minutes: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError("minutes は int で指定してください")
    # 範囲を確認する
    if minutes < 0:
        raise ValueError("minutes は 0 以上である必要があります")
    # 時間と分に分ける
    hours, rest = divmod(minutes, 60)
    # 1 時間未満は分だけの表示にする
    if hours == 0:
        return f"{rest} 分"
    return f"{hours} 時間 {rest} 分"
