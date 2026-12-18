# 判断: 純粋関数。副作用なし。
# 1 行の文字数（int 0 以上）を「N 文字」の表示文字列にする（U9344）。
# 外部への通信・時刻の取得・保存は行わない。


# {"責務":"1 行の文字数を表示用の文字列にする","処理":["n が int（bool を除く）かを確かめる","n が負なら ValueError にする","「N 文字」を返す"],"引数":{"n":"1 行の文字数（int、0 以上）"},"戻り値":"表示用の文字列","エラー":"n が int でない時（bool を含む）は TypeError、負の時は ValueError"}
def neo_data_line_length_text(n):
    # bool は int の一種だが、文字数としては扱わず拒否する
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("文字数は int で指定してください")
    if n < 0:
        raise ValueError("文字数は 0 以上で指定してください")
    return f"{n} 文字"
