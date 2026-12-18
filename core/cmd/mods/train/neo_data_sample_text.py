# 判断: 純粋関数。副作用なし。
# {"責務":"見本の件数を表示用の文字列にする","処理":"0 件なら「見本なし」、1 件以上なら「見本 N 件」を返す","引数":"n: 見本の件数（int 0 以上）","戻り値":"表示用の文字列","エラー":"n が int 以外（bool を含む）なら TypeError、負なら ValueError","補足":"副作用なし"}
def neo_data_sample_text(n):
    # 型と範囲を先に検査する。bool は int の一種だが数値として扱わない。
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int である必要があります")
    if n < 0:
        raise ValueError("n は 0 以上である必要があります")
    # 0 件は見本がないことを示す文言にする。
    if n == 0:
        return "見本なし"
    return f"見本 {n} 件"
