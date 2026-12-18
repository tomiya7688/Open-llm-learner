# 判断: 純粋関数。副作用なし。


# {"責務": "生成の断片の数を表示用の文にする", "処理": "数の型と範囲を確かめ、「断片 N 個」の形に整える", "引数": {"count": "断片の数（int 0 以上）"}, "戻り値": "「断片 N 個」の文字列（str）", "エラー": {"TypeError": "int 以外、または bool", "ValueError": "0 未満"}}
def neo_chat_stream_chunk_text(count: int) -> str:
    # bool は int として扱わず、型エラーにする
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 断片の数は負にならないため、負の値は値エラーにする
    if count < 0:
        raise ValueError("count は 0 以上にしてください")
    return f"断片 {count} 個"
