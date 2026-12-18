# 判断: 純粋関数。副作用なし。


# {"責務": "隠れ層の幅が 8 の倍数かを検査する", "処理": "幅が 8 で割り切れれば ok、そうでなければ problems に「幅は 8 の倍数にする」を入れる", "引数": {"hidden_size": "隠れ層の幅。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "hidden_size が int でない（bool を含む）", "ValueError": "hidden_size が 1 未満"}}
def neo_hidden_size_check(hidden_size: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(hidden_size, bool) or not isinstance(hidden_size, int):
        raise TypeError("hidden_size は int で指定してください")
    # 仕様上の下限（1 以上）を確認する
    if hidden_size < 1:
        raise ValueError("hidden_size は 1 以上である必要があります")
    # 8 の倍数なら ok、そうでなければ問題を 1 件入れる
    if hidden_size % 8 == 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["幅は 8 の倍数にする"]}
