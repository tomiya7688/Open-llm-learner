# 判断: 純粋関数。副作用なし。
# {"責務": "会話の往復数を「N 往復」の表示文字列にする", "処理": "turns を int として確認し、0 以上なら「N 往復」の文字列を作る", "引数": {"turns": "会話の往復数。0 以上の int"}, "戻り値": "「N 往復」の文字列", "エラー": {"TypeError": "turns が int でない（bool を含む）", "ValueError": "turns が負"}}
def chat_turn_count_text(turns: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(turns, bool) or not isinstance(turns, int):
        raise TypeError("turns は int で指定してください")
    # 範囲を確認する
    if turns < 0:
        raise ValueError("turns は 0 以上である必要があります")
    return f"{turns} 往復"
