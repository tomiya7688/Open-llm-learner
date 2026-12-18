# 判断: 純粋関数。副作用なし。
# {"責務":"件数と問題数から検査の要約文字列を作る","処理":"問題数が 0 なら「問題なし（N 件）」、1 以上なら「問題 N 件（N 件）」を返す","引数":"count: 件数（int 0 以上）、problems: 問題数（int 0 以上、count 以下）","戻り値":"表示用の文字列","エラー":"型が違えば TypeError（bool を含む）、負や problems が count を超えれば ValueError","補足":"副作用なし"}
def neo_data_ok_summary_text(count, problems):
    # 両方が int であることを先に確かめる。bool は数値として扱わない。
    for name, value in (("count", count), ("problems", problems)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります")
    if count < 0 or problems < 0:
        raise ValueError("件数と問題数は 0 以上である必要があります")
    # 問題数が件数を超えることは矛盾なので拒否する。
    if problems > count:
        raise ValueError("問題数は件数以下である必要があります")
    if problems == 0:
        return f"問題なし（{count} 件）"
    return f"問題 {problems} 件（{count} 件）"
