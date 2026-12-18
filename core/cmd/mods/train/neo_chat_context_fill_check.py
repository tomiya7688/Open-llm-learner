# 判断: 純粋関数。副作用なし。
# 使った文脈の割合が上限以下かを確かめ、超えていれば問題の文言を返す（U9167）。外部への通信・保存は行わない。
# {"責務":"文脈の使用割合が上限以下かを確かめ、超えたら問題を並べる","処理":"割合と上限の型と範囲を検査し、割合が上限以下なら ok、超えたら「文脈がほぼ満杯」を problems に入れる","引数":"ratio は使った文脈の割合（float 0 から 1）、cap は上限（float 0 から 1）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"ratio または cap が float でない（bool や int を含む）時は TypeError。NaN または範囲外の時は ValueError"}
def neo_chat_context_fill_check(ratio: float, cap: float) -> dict:
    # 型を先に確認する（int や bool は float として扱わない）
    if not isinstance(ratio, float):
        raise TypeError("ratio は float で指定してください")
    if not isinstance(cap, float):
        raise TypeError("cap は float で指定してください")
    # NaN と範囲外を確かめる
    if ratio != ratio or cap != cap:
        raise ValueError("NaN は指定できません")
    if not (0.0 <= ratio <= 1.0):
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    if not (0.0 <= cap <= 1.0):
        raise ValueError("cap は 0 以上 1 以下である必要があります")
    # 上限以下なら ok、超えたら問題を一つ入れる
    if ratio <= cap:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文脈がほぼ満杯"]}
