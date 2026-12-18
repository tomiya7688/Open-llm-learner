# 判断: 純粋関数。副作用なし。


# {"責務":"下書きの文字数を表示用の文字列にする","処理":"count の型と範囲を確かめ、0 なら「下書きなし」、1 以上なら「下書き N 文字」にする","引数":"count は下書きの文字数（int、0 以上）","戻り値":"「下書き N 文字」または「下書きなし」の文字列","エラー":"型が違う（bool を含む）時は TypeError。0 未満の時は ValueError"}
def neo_chat_draft_save_text(count):
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は整数で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if count == 0:
        return "下書きなし"
    return f"下書き {count} 文字"
