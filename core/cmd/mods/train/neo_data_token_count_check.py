# 判断: 純粋関数。副作用なし。
# 補足: トークンの数は 0 以上 10^12 以下の int なら ok とする。超えたら problems に入れる。

# トークンの数の上限（10^12）
_TOKEN_MAX = 10**12


# {"責務":"トークンの数が上限内かを検査する","処理":"型（bool を除く int）を確かめ、0 以上 10^12 以下なら ok、超えたら上限の問題を入れて返す","引数":{"count":"トークンの数。int（bool 不可）"},"戻り値":{"ok":"範囲内なら true","problems":"範囲外の時だけ「トークンの数が 0 以上 10^12 以下ではない」を入れた list"},"エラー":"int でない（bool を含む）時は TypeError"}
def neo_data_token_count_check(count: int) -> dict:
    # 型を先に確認する（bool は int 扱いのため除外する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲内なら ok、範囲外なら問題を一つ入れる
    if 0 <= count <= _TOKEN_MAX:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["トークンの数が 0 以上 10^12 以下ではない"]}
