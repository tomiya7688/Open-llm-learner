# 判断: 件数は 0 以上の int に限る。bool は数値として扱わず TypeError にする。
# {"責務": "メッセージ数を表示用の一行にする", "処理": "count が 0 以上の int であることを確かめ、「N 件のメッセージ」の形で返す", "引数": {"count": "メッセージ数（int、0 以上）"}, "戻り値": "「N 件のメッセージ」の形の文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_msg_count_text_u8754(count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"{count} 件のメッセージ"
