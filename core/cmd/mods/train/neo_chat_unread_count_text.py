# 判断: 純粋関数。副作用なし。
# 未読の数を「未読 N 件」または「未読なし」の文字列に変えるモジュール（U9225）。外部への通信・I/O は行わない。


# {"責務":"未読の数を表示用の文字列に変える","処理":"型と範囲を確かめ、0 なら「未読なし」、1 以上なら「未読 N 件」を返す","引数":"count: int。0 以上の未読の数","戻り値":"表示用の文字列（str）","エラー":"count が int 以外（bool と float を含む）なら TypeError。0 未満なら ValueError"}
def unread_count_text(count):
    # bool は int の子クラスなので、先に型を厳密に見て弾く。
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int にしてください")
    if count < 0:
        raise ValueError("count は 0 以上にしてください")
    # 未読が無い時は専用の文言にする。
    if count == 0:
        return "未読なし"
    return f"未読 {count} 件"
