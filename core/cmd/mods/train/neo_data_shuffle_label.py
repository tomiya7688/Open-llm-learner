# 判断: 純粋関数。副作用なし。


# {"責務":"並べ替えの設定を「並べ替える」「並べ替えない」の表示にする","処理":"shuffle が bool か確かめ、True なら「並べ替える」、False なら「並べ替えない」を返す","引数":{"shuffle":"並べ替えの設定（bool）"},"戻り値":"表示の str","副作用":"なし","エラー":"shuffle が bool でない時（int を含む）は TypeError"}
def neo_data_shuffle_label(shuffle):
    # bool 以外（int の 1 や 0 を含む）は拒否する
    if not isinstance(shuffle, bool):
        raise TypeError("shuffle は bool で指定してください")
    return "並べ替える" if shuffle else "並べ替えない"
