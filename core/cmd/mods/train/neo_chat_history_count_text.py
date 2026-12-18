# 判断: 純粋関数。副作用なし。


# {"責務":"会話の履歴の件数を表示用の文字にする","処理":["int かを確かめる","負数なら ValueError にする","0 なら「履歴なし」、1 以上なら「履歴 N 件」を返す"],"引数":"count: 会話の履歴の件数（int、0 以上）","戻り値":"表示用の文字（str）","エラー":"int 以外（bool を含む）は TypeError、0 未満は ValueError"}
def neo_chat_history_count_text(count):
    # bool は int の下位型なので、型を厳しく確かめる（True を 1 として扱わない）
    if type(count) is not int:
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    if count == 0:
        return "履歴なし"
    return f"履歴 {count} 件"
