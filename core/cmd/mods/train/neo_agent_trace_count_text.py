# 判断: 純粋関数。副作用なし。
# {"責務":"記録の件数を表示用の文字列にする","処理":"型と範囲を検査し、0 なら「記録なし」、1 以上なら「記録 N 件」にする","引数":{"count":"記録の件数（int、0 以上）"},"戻り値":"表示用の str","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が負の数"}}


# {"責務":"整数かどうかを判定する（bool は int として扱わない）","処理":"int 型で、かつ bool でないかを返す","引数":{"value":"判定する値"},"戻り値":"int（bool 以外）なら True","エラー":"なし"}
def _is_plain_int(value):
    # bool は int の一種だが、件数としては拒否する
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":"記録の件数を表示用の文字列にする","処理":"型と範囲を検査し、表示文字列を組み立てる","引数":{"count":"記録の件数（int）"},"戻り値":"str","エラー":{"TypeError":"int でない","ValueError":"負の数"}}
def neo_agent_trace_count_text(count):
    # 型が違えば TypeError にする
    if not _is_plain_int(count):
        raise TypeError("count は int である必要があります")
    # 件数は 0 以上である必要がある
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 件のときは別の表示にする
    if count == 0:
        return "記録なし"
    return "記録 {} 件".format(count)
