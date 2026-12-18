# 判断: 純粋関数。副作用なし。
# 文脈から省いた発言の件数を、利用者に見せる文字列にする（U9168）。外部への通信・保存は行わない。
# {"責務":"文脈から省いた発言の件数を表示文字列にする","処理":"件数の型と範囲を検査し、0 なら「省いていない」、1 以上なら「古い N 件を省いた」を作る","引数":"count は省いた発言の件数（int 0 以上）","戻り値":"「省いていない」または「古い N 件を省いた」の文字列","エラー":"count が int でない（bool を含む）時は TypeError。負の時は ValueError"}
def neo_chat_trim_count_text(count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 件は省いていないことを示す
    if count == 0:
        return "省いていない"
    return f"古い {count} 件を省いた"
