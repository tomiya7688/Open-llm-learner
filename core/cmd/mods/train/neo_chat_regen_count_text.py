# 判断: 純粋関数。副作用なし。


# {"責務": "再生成の回数を表示文にする", "処理": "型と範囲を検査し、0 なら「再生成なし」、1 以上なら「再生成 N 回」にする", "引数": {"count": "再生成の回数（int、0 以上）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "count が int でない（bool も含む）", "ValueError": "count が 0 未満"}}
def neo_chat_regen_count_text(count: int) -> str:
    # bool は int の一種だが回数としては扱わないので拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("再生成の回数は int で指定してください")
    # 負の回数は仕様外なので ValueError にする
    if count < 0:
        raise ValueError("再生成の回数は 0 以上にしてください")
    if count == 0:
        return "再生成なし"
    return f"再生成 {count} 回"
