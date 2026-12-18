# 判断: 純粋関数。副作用なし。


# {"責務":"エージェントの記憶の件数を表示用の文にする","処理":"件数の型と範囲を確認し、「記憶 N 件」の形の文字列を作る","引数":{"count":"記憶の件数（int、0 以上）"},"戻り値":"「記憶 N 件」の形の str","エラー":{"TypeError":"count が int でない（bool を含む）時","ValueError":"count が負の時"}}
def neo_agent_memory_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 件数は 0 以上である必要がある
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"記憶 {count} 件"
