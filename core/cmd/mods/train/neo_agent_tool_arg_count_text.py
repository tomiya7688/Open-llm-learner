# 判断: 純粋関数。副作用なし。
"""道具の引数の数を表示文字列にする純粋関数。"""


# {"責務":"道具の引数の数を表示文字列にする","処理":"0なら「引数なし」、1以上なら「引数 N 個」の形にする","引数":"count（int、0以上の引数の数）","戻り値":"表示用の str","エラー":"int 以外（bool を含む）は TypeError、0未満は ValueError"}
def neo_agent_tool_arg_count_text(count):
    # bool は int の部分類だが数値として扱わず拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int である必要があります")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if count == 0:
        return "引数なし"
    return f"引数 {count} 個"
