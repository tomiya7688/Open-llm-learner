# 判断: 純粋関数。副作用なし。
# 計画の段階数を画面に出す文にする（U9200）。段階が 0 の時は「計画なし」にする。
# {"責務":"計画の段階数を表示用の文にする","処理":"段階数が 0 なら「計画なし」、1 以上なら「N 段階」の文にする","引数":"count: 計画の段階数（int、0 以上）","戻り値":"「計画なし」または「N 段階」の str","エラー":"TypeError: count が int でない、または bool の場合。ValueError: count が負の場合"}


# {"責務":"計画の段階数を表示用の文にする","処理":"型と範囲を検査し、0 は「計画なし」、1 以上は「N 段階」にする","引数":"count: 計画の段階数（int、0 以上）","戻り値":"「計画なし」または「N 段階」の str","エラー":"TypeError: int でない、または bool の場合。ValueError: 負の場合"}
def neo_agent_plan_step_count_text(count: int) -> str:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の段階数は拒否する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 段階は計画なし、それ以外は段階数を並べる
    if count == 0:
        return "計画なし"
    return f"{count} 段階"
