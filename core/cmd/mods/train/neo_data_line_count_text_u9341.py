# 判断: 純粋関数。副作用なし。
# データの行数（int 0 以上）を「N 行」の表示文字列にする（U9341）。
# 外部への通信・時刻の取得・保存は行わない。


# {"責務":"データの行数を表示用の文字列にする","処理":["n が int（bool を除く）かを確かめる","n が負なら ValueError にする","0 なら「データなし」を返す","それ以外は「N 行」を返す"],"引数":{"n":"データの行数（int、0 以上）"},"戻り値":"表示用の文字列","エラー":"n が int でない時（bool を含む）は TypeError、負の時は ValueError"}
def neo_data_line_count_text_u9341(n):
    # bool は int の一種だが、行数としては扱わず拒否する
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("行数は int で指定してください")
    if n < 0:
        raise ValueError("行数は 0 以上で指定してください")
    # 0 行のときは件数を出さず、データがないことを示す
    if n == 0:
        return "データなし"
    return f"{n} 行"
