# 判断: 純粋関数。副作用なし。
# {"責務":"困惑度が上限以下かを検査する","処理":"困惑度と上限の型と範囲を確かめ、困惑度が上限以下なら ok、超えたら「困惑度が高い」を problems に入れる","引数":{"ppl":"困惑度（float、0 より大きい）","limit":"上限（float、1 以上）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"float でない時は TypeError。範囲外の値は ValueError"}
def neo_eval_ppl_check(ppl, limit):
    # 型を先に確かめる（bool は int と同じく拒否する）
    if isinstance(ppl, bool) or not isinstance(ppl, float):
        raise TypeError("ppl は float で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, float):
        raise TypeError("limit は float で指定してください")
    # 範囲を確かめる
    if ppl <= 0:
        raise ValueError("ppl は 0 より大きい値で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    # 上限以下なら ok、超えたら問題として返す
    if ppl <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["困惑度が高い"]}
