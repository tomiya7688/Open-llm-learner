# 判断: 生成サンプル数の入力は int の 0 以上とする。負の値は入力の前提違反として ValueError、型違い（bool を含む）は TypeError とする。0 以上の値のうち 1 以上 20 以下を ok とし、0 や 20 を超える値は範囲外として problems に入れる。


# {"責務": "生成サンプル数が許容範囲にあるかを検査する", "処理": "count が 1 以上 20 以下なら ok を返し、それ以外は problems に「サンプル数の範囲外」を入れて返す", "引数": {"count": "生成サンプル数。0 以上の int"}, "戻り値": "{\"ok\": 真偽値, \"problems\": 問題の文字列のリスト}", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_sample_pick_check_u8809(count: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 入力の前提（0 以上）を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 1 以上 20 以下を許容する
    if 1 <= count <= 20:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["サンプル数の範囲外"]}
