# 判断: 純粋関数。副作用なし。


# {"責務":"会話の件数を人が読む文言にする","処理":"型と範囲を確かめ、0 件は「会話なし」、1 件以上は「N 件の会話」にする","引数":"count: 会話の件数（int、0 以上）","戻り値":"文言（str）","エラー":"int 以外や bool は TypeError、負の値は ValueError"}
def neo_chat_session_count_text(count: int) -> str:
    # bool は int として扱わず、型エラーにする
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 0 件は件数を出さずに「会話なし」とする
    if count == 0:
        return "会話なし"
    return f"{count} 件の会話"
