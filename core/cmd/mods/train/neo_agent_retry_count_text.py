# 判断: 純粋関数。副作用なし。
# 再試行の回数を表示用の文字列にする（U9253）。
# 外部への通信・時刻の取得・保存は行わない。


# {"責務":"再試行の回数を「再試行 N 回」または「再試行なし」の文字列にする","処理":["count が int（bool を除く）かを確かめる","0 未満なら ValueError にする","0 なら「再試行なし」、それ以外は「再試行 N 回」にする"],"引数":{"count":"再試行の回数（int、0 以上）"},"戻り値":{"text":"表示用の文字列"},"エラー":"count が int でない時（bool を含む）は TypeError、0 未満の時は ValueError"}
def neo_agent_retry_count_text(count):
    # bool は int の一種だが、回数としては扱わず拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("再試行の回数は int で指定してください")
    # 仕様の範囲（0 以上）から外れる値は拒否する
    if count < 0:
        raise ValueError("再試行の回数は 0 以上にしてください")
    if count == 0:
        return "再試行なし"
    return "再試行 " + str(count) + " 回"
