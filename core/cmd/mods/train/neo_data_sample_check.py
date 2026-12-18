# 判断: 純粋関数。副作用なし。
# {"責務":"見本の件数が 1 件以上あるかを検査する","処理":"1 件以上なら ok、0 件なら問題「見本がない」を入れて返す","引数":"n: 見本の件数（int 0 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"n が int 以外（bool を含む）なら TypeError、負なら ValueError","補足":"副作用なし"}
def neo_data_sample_check(n):
    # 型と範囲を先に検査する。bool は int として扱わない。
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int である必要があります")
    if n < 0:
        raise ValueError("n は 0 以上である必要があります")
    # 見本が 1 件以上あれば問題なし。
    if n >= 1:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["見本がない"]}
