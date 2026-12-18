# 判断: 純粋関数。副作用なし。
# コードブロックの数を表示文に変える（U9277）。外部への通信・保存は行わない。


# {"責務":"コードブロックの数を画面に出す文にする","処理":"int か確かめ、0 なら「コードなし」、1 以上なら「コード N 個」を作る","引数":{"count":"コードブロックの数（int、0 以上）"},"戻り値":"表示文（str）","エラー":"int でない・bool の時は TypeError。負の時は ValueError"}
def neo_chat_code_block_count_text(count):
    # bool は int として扱わず拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("コードブロックの数は int で指定してください")
    if count < 0:
        raise ValueError("コードブロックの数は 0 以上で指定してください")
    if count == 0:
        return "コードなし"
    return "コード " + str(count) + " 個"
