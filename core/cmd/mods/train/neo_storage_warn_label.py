# 判断: 空き容量が必要量の 2 倍以上なら「余裕あり」、1 倍以上なら「ぎりぎり」、未満なら「不足」とする。負の値と型違い（bool を含む）は例外にする。


# {"責務": "空き容量と必要量から保存の余裕を表す日本語のラベルを決める", "処理": "free_bytes が need_bytes の 2 倍以上なら「余裕あり」、1 倍以上なら「ぎりぎり」、それ未満なら「不足」を返す", "引数": {"free_bytes": "空き容量（バイト）。0 以上の int", "need_bytes": "必要量（バイト）。0 以上の int"}, "戻り値": "「余裕あり」「ぎりぎり」「不足」のいずれか", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "free_bytes または need_bytes が負"}}
def neo_storage_warn_label(free_bytes: int, need_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(free_bytes, bool) or not isinstance(free_bytes, int):
        raise TypeError("free_bytes は int で指定してください")
    if isinstance(need_bytes, bool) or not isinstance(need_bytes, int):
        raise TypeError("need_bytes は int で指定してください")
    # 値の範囲を確認する
    if free_bytes < 0:
        raise ValueError("free_bytes は 0 以上である必要があります")
    if need_bytes < 0:
        raise ValueError("need_bytes は 0 以上である必要があります")
    # 必要量に対する空き容量の倍率でラベルを決める（割り算を使わず比較する）
    if free_bytes >= need_bytes * 2:
        return "余裕あり"
    if free_bytes >= need_bytes:
        return "ぎりぎり"
    return "不足"
