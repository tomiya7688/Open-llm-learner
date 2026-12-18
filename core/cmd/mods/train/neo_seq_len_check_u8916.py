# 判断: 純粋関数。副作用なし。


# {"責務": "系列長が上限以下かを検査する", "処理": "系列長が上限以下なら ok、超えていれば problems に「系列長が上限超過」を入れる", "引数": {"seq_len": "系列長。1 以上の int", "max_len": "上限。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "seq_len または max_len が int でない（bool を含む）", "ValueError": "seq_len または max_len が 1 未満"}}
def neo_seq_len_check_u8916(seq_len: int, max_len: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(seq_len, bool) or not isinstance(seq_len, int):
        raise TypeError("seq_len は int で指定してください")
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise TypeError("max_len は int で指定してください")
    # 仕様上の下限（1 以上）を確認する
    if seq_len < 1:
        raise ValueError("seq_len は 1 以上である必要があります")
    if max_len < 1:
        raise ValueError("max_len は 1 以上である必要があります")
    # 上限以下なら ok、超えたら問題を 1 件入れる
    if seq_len <= max_len:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["系列長が上限超過"]}
